from pydantic import BaseModel, Field
from typing import Literal, Optional, List
from enum import Enum


class InputType(str, Enum):
    TEXT = "text"
    URL = "url"
    DEEP_RESEARCH = "deep_research"


class ContentType(str, Enum):
    REPORT = "report"      # 报告类文章
    DIALOGUE = "dialogue"  # 对话类（访谈、播客、Q&A）


class ArticleInput(BaseModel):
    input_type: InputType
    content: str = Field(..., description="Text content, URL, or research topic")
    content_type: ContentType = Field(default=ContentType.REPORT, description="Content type: report or dialogue")
    skip_segmentation: bool = Field(default=False, description="Skip LLM segmentation for manual mode")


class Section(BaseModel):
    title: str = Field(..., description="Section title")
    key_points: List[str] = Field(default_factory=list, description="Key points with specific facts")
    data_highlights: List[str] = Field(default_factory=list, description="Key statistics or numbers")
    quotes: List[str] = Field(default_factory=list, description="Important quotes")
    examples: List[str] = Field(default_factory=list, description="Concrete examples")
    technical_details: List[str] = Field(default_factory=list, description="Technical terms and details")
    context: str = Field(default="", description="Background context")
    summary: str = Field(default="", description="Section summary")
    full_content: str = Field(default="", description="Full original content")
    # 段落范围（用于分段）
    start_para: int = Field(default=0, description="Starting paragraph number (1-based)")
    end_para: int = Field(default=0, description="Ending paragraph number (1-based, inclusive)")


class ArticleSections(BaseModel):
    title: str = Field(..., description="Article title")
    sections: List[Section] = Field(..., description="Extracted sections")


class SegmentExtractionRequest(BaseModel):
    segments: List[str] = Field(..., description="List of text segments to extract content from")
    title: str = Field(default="", description="Optional article title")
    custom_prompt: Optional[str] = Field(default=None, description="自定义内容提取prompt")


# ===== 分段相关模型 =====

class SectionRange(BaseModel):
    """分段结果：段落范围"""
    start: int = Field(..., description="起始段落号 (1-based)")
    end: int = Field(..., description="结束段落号 (1-based, inclusive)")
    is_start_fragment: bool = Field(default=False, description="是否是开头残片")
    is_end_fragment: bool = Field(default=False, description="是否是结尾残片")


class SegmentationResult(BaseModel):
    """分段结果"""
    sections: List[SectionRange] = Field(..., description="分段列表")
    total_paragraphs: int = Field(..., description="总段落数")
    normalized_text: str = Field(default="", description="标准化后的文本（用于前端显示）")


class SegmentationRequest(BaseModel):
    """分段请求"""
    text: str = Field(..., description="文章内容")


class ContentExtractionRequest(BaseModel):
    """内容提取请求"""
    text: str = Field(..., description="文章原文")
    sections: List[SectionRange] = Field(..., description="用户确认的分段")
    title: str = Field(default="", description="文章标题")
    custom_prompt: Optional[str] = Field(default=None, description="自定义内容提取prompt")


class SlideType(str, Enum):
    TITLE = "title"
    CONTENT = "content"
    DATA = "data"
    QUOTE = "quote"
    SUMMARY = "summary"


class SlideDesign(BaseModel):
    slide_type: SlideType = Field(..., description="Type of slide")
    headline: str = Field(..., description="Main headline - impactful and specific")
    subheadline: str = Field(default="", description="Supporting subheadline with key insight")
    key_message: str = Field(default="", description="The core message this slide conveys")
    bullet_points: List[str] = Field(default_factory=list, description="Detailed bullet points with specific facts")
    data_visualization: str = Field(default="", description="How to visualize data: charts, numbers, comparisons")
    featured_quote: str = Field(default="", description="A powerful quote to display if relevant")
    supporting_facts: List[str] = Field(default_factory=list, description="Additional facts to include")
    visual_concept: str = Field(default="", description="Detailed visual concept: imagery, icons, graphics")
    color_scheme: str = Field(default="white background with dark text", description="Color scheme")
    typography_notes: str = Field(default="", description="Font sizes, emphasis, hierarchy")
    layout_description: str = Field(default="", description="Detailed layout: positioning, spacing, alignment")


class GenerateRequest(BaseModel):
    sections: List[Section]
    title: str
    subtitle: str = Field(default="", description="Cover slide subtitle")
    author: str = Field(default="", description="Cover slide author")
    date: str = Field(default="", description="Cover slide date")
    aspect_ratios: List[Literal["16:9", "9:16"]] = Field(default=["16:9", "9:16"])
    resolution: str = Field(default="4K")
    style: Literal["apple", "professional", "mckinsey", "jiazi"] = Field(default="jiazi")
    show_cover: bool = Field(default=True, description="Whether to generate cover slide")
    custom_title_prompt: Optional[str] = Field(default=None, description="自定义封面页生成prompt")
    custom_content_prompt: Optional[str] = Field(default=None, description="自定义内容页生成prompt")


class GeneratedSlide(BaseModel):
    section_index: int
    section_title: str
    aspect_ratio: str
    image_path: str
    image_url: str


class GenerationProgress(BaseModel):
    task_id: str
    status: Literal["pending", "processing", "completed", "failed"]
    current_step: str
    progress: float  # 0.0 to 1.0
    completed_slides: List[GeneratedSlide] = Field(default_factory=list)
    error: Optional[str] = None


class TaskResult(BaseModel):
    task_id: str
    title: str
    slides: List[GeneratedSlide]
    total_sections: int
