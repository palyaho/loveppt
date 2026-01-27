from fastapi import APIRouter, HTTPException
from app.models.schemas import (
    ArticleInput, ArticleSections, InputType,
    SegmentExtractionRequest, SegmentationRequest, SegmentationResult,
    ContentExtractionRequest
)
from app.services.article_parser import parse_article
from app.services.section_extractor import segment_article
from app.services.content_extractor import extract_all_sections, get_default_extraction_prompt
import traceback

router = APIRouter(prefix="/api/article", tags=["article"])


@router.get("/extraction-prompt")
async def get_extraction_prompt():
    """返回默认的内容提取 prompt"""
    return {"prompt": get_default_extraction_prompt()}


@router.post("/segment", response_model=SegmentationResult)
async def segment_text(request: SegmentationRequest):
    """
    Step 1: 对文章进行分段，返回段落范围列表

    用户可在前端查看并手动调整分段结果。
    """
    try:
        print(f"[DEBUG] Segmenting text, length: {len(request.text)}")

        result = await segment_article(request.text)

        print(f"[DEBUG] Segmentation complete: {len(result.sections)} sections")
        return result

    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extract", response_model=ArticleSections)
async def extract_content(request: ContentExtractionRequest):
    """
    Step 2: 根据用户确认的分段，提取 PPT 核心信息

    在用户确认分段后调用，提取每个章节的结构化内容。
    """
    try:
        print(f"[DEBUG] Extracting content for {len(request.sections)} sections")
        if request.custom_prompt:
            print(f"[DEBUG] Using custom prompt")

        result = await extract_all_sections(
            text=request.text,
            ranges=request.sections,
            title=request.title,
            custom_prompt=request.custom_prompt
        )

        print(f"[DEBUG] Extraction complete: {len(result.sections)} sections")
        return result

    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/parse", response_model=SegmentationResult)
async def parse_and_segment(input_data: ArticleInput):
    """
    解析文章并分段（合并 parse + segment）

    支持 URL、文本输入，返回分段结果供用户确认。
    如果 skip_segmentation=True，仅返回解析后的文本，不进行 LLM 分段。
    """
    try:
        print(f"[DEBUG] input_type: {input_data.input_type}, content length: {len(input_data.content)}, skip_segmentation: {input_data.skip_segmentation}")

        # Parse the article content
        article_text = await parse_article(
            input_type=input_data.input_type.value,
            content=input_data.content
        )
        print(f"[DEBUG] article_text length: {len(article_text)}")

        if input_data.skip_segmentation:
            # Skip LLM segmentation, return text only for manual segmentation
            # Extract title from first non-empty line
            lines = article_text.split('\n')
            title = next((line.strip() for line in lines if line.strip()), '未命名')
            if len(title) > 50:
                title = title[:50] + '...'

            return SegmentationResult(
                title=title,
                normalized_text=article_text,
                sections=[]
            )

        # Segment the article
        result = await segment_article(article_text)
        print(f"[DEBUG] segments: {len(result.sections)}")

        return result

    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extract-segments", response_model=ArticleSections)
async def extract_segments(request: SegmentExtractionRequest):
    """
    [兼容旧接口] 从用户已分好的文本段落中提取内容

    注意：新流程建议使用 /segment + /extract 两步接口
    """
    try:
        print(f"[DEBUG] Extracting from {len(request.segments)} segments")
        if request.custom_prompt:
            print(f"[DEBUG] Using custom prompt")

        # 转换为新格式：每个 segment 作为一个完整章节
        from app.models.schemas import SectionRange
        ranges = []
        current_para = 1
        all_lines = []  # 收集所有行，保持原始顺序

        for segment in request.segments:
            if not segment.strip():
                continue
            # 获取这个 segment 的所有行（包括空行）
            segment_lines = segment.split('\n')
            start_para = current_para
            end_para = current_para + len(segment_lines) - 1

            ranges.append(SectionRange(
                start=start_para,
                end=end_para,
                is_start_fragment=False,
                is_end_fragment=False
            ))

            all_lines.extend(segment_lines)
            current_para = end_para + 1

        # 用单个换行连接，保持行号一致
        full_text = '\n'.join(all_lines)

        result = await extract_all_sections(
            text=full_text,
            ranges=ranges,
            title=request.title,
            custom_prompt=request.custom_prompt
        )

        print(f"[DEBUG] Extracted {len(result.sections)} sections")
        return result

    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
