import tiktoken
import json
from openai import AsyncOpenAI
from app.models.schemas import SectionRange, SegmentationResult
from app.config import get_settings
from typing import List

# 最大 token 数（留余量给 prompt）
MAX_CHUNK_TOKENS = 8000

# 预分析 Prompt：分析文章结构，给出分段指导
PRE_ANALYSIS_PROMPT = """你是PPT编写专家。分析这篇文章，给出分段指导（用于后续大模型分段）。

## 任务

为这篇文章制定一级分段逻辑，每段对应一页PPT。

## 要求

1. **分段逻辑**：说明按什么维度切分（如：按人物/按时间线/按论点/按产品/按阶段）
2. **段落构成**：每个一级段落通常包含哪些内容模块（如：观点+案例+数据）
3. **边界信号**：什么特征表示进入新段落

注意：
- 只要一级平铺分段，无二级
- 不含标题页和结尾页
- 当前是文章前部，指导需适用于全文
- 少于200字，只给逻辑，不给具体结果

## 输出格式

{
  "segmentation_logic": "分段维度和逻辑",
  "section_components": "每段通常包含的内容模块",
  "boundary_signals": "新段落的识别特征"
}

只输出 JSON，不要解释。"""

# 分段 Prompt：带预分析结果（分成前后两部分，中间插入 analysis_result）
SEGMENTATION_PROMPT_PART1 = """你是文章分段专家。将段落按语义分成章节，返回段落范围。

## 分段指导

"""

SEGMENTATION_PROMPT_PART2 = """

## 分段原则

1. 按上述逻辑切分，每段对应一页PPT
2. 语义完整性优先，相关内容不拆开
3. 识别 boundary_signals 进行切分

## 残片处理

这是长文的一个片段：
- **开头残片** (is_start_fragment=true)：像是上文延续，缺少引入
- **结尾残片** (is_end_fragment=true)：话题未收尾，明显被截断

## 输出格式

{
  "sections": [
    {"start": 1, "end": 10, "is_start_fragment": false, "is_end_fragment": false},
    {"start": 11, "end": 25, "is_start_fragment": false, "is_end_fragment": false}
  ]
}

- start/end：使用输入文本中的实际段落编号（如 [433] 则 start=433）
- 必须覆盖所有段落，不能遗漏

只输出 JSON。"""


def count_tokens(text: str) -> int:
    """估算文本的 token 数量"""
    try:
        encoding = tiktoken.encoding_for_model("gpt-4o")
        return len(encoding.encode(text))
    except Exception:
        return int(len(text) / 1.5)


def add_paragraph_numbers(text: str) -> tuple[str, int]:
    """给文本添加段落编号，返回带编号的文本和段落总数

    注意：空行也算段落，保持行号和段落号 1:1 对应，方便前端映射
    """
    lines = text.split('\n')
    numbered_lines = []

    for i, line in enumerate(lines):
        para_num = i + 1
        stripped = line.strip()
        if stripped:
            numbered_lines.append(f"[{para_num}] {stripped}")
        else:
            numbered_lines.append(f"[{para_num}]")  # 空行也标号

    return '\n'.join(numbered_lines), len(lines)


def split_to_paragraphs(text: str) -> List[str]:
    """将文本拆分成段落列表（包含空行，保持行号对应）"""
    lines = text.split('\n')
    return [line.strip() for line in lines]


def chunk_numbered_text(numbered_text: str, max_tokens: int = MAX_CHUNK_TOKENS) -> List[tuple[str, int, int]]:
    """
    将带编号的文本按 token 限制切分成多个 chunk
    返回: [(chunk_text, start_para, end_para), ...]

    注意：如果最后一个 chunk 太小（< max_tokens 的 50%），会与倒数第二个 chunk 合并后重新平分
    """
    lines = numbered_text.split('\n')
    chunks = []
    current_chunk = []
    current_tokens = 0
    chunk_start = 1
    current_para = 0

    for line in lines:
        if not line.strip():
            continue

        # 解析段落号
        if line.startswith('['):
            try:
                para_num = int(line[1:line.index(']')])
                current_para = para_num
            except:
                pass

        line_tokens = count_tokens(line)

        # 如果加上这行会超限，先保存当前 chunk
        if current_tokens + line_tokens > max_tokens and current_chunk:
            chunks.append((
                '\n'.join(current_chunk),
                chunk_start,
                current_para - 1
            ))
            current_chunk = []
            current_tokens = 0
            chunk_start = current_para

        current_chunk.append(line)
        current_tokens += line_tokens

    # 最后一个 chunk
    if current_chunk:
        chunks.append((
            '\n'.join(current_chunk),
            chunk_start,
            current_para
        ))

    # 平衡最后两个 chunk：如果最后一个 chunk 太小，与倒数第二个合并后重新平分
    if len(chunks) >= 2:
        last_chunk_tokens = count_tokens(chunks[-1][0])
        # 如果最后一个 chunk 不到 max_tokens 的 50%，进行平分
        if last_chunk_tokens < max_tokens * 0.5:
            print(f"[SectionExtractor] 最后一个 chunk 较小 ({last_chunk_tokens} tokens)，与倒数第二个平分")

            # 取出最后两个 chunk
            second_last = chunks[-2]
            last = chunks[-1]
            chunks = chunks[:-2]

            # 合并两个 chunk 的所有行
            combined_lines = second_last[0].split('\n') + last[0].split('\n')
            combined_start = second_last[1]
            combined_end = last[2]

            # 计算目标 token 数（平分）
            total_tokens = count_tokens('\n'.join(combined_lines))
            target_tokens = total_tokens // 2

            # 重新分割：找到接近中点的位置
            new_chunk1 = []
            new_chunk1_tokens = 0
            split_idx = 0

            for i, line in enumerate(combined_lines):
                if not line.strip():
                    continue
                line_tokens = count_tokens(line)
                # 如果加上这行会超过目标，检查是否更接近目标
                if new_chunk1_tokens + line_tokens > target_tokens:
                    # 比较加上这行 vs 不加这行，哪个更接近目标
                    diff_with = abs(new_chunk1_tokens + line_tokens - target_tokens)
                    diff_without = abs(new_chunk1_tokens - target_tokens)
                    if diff_with < diff_without:
                        new_chunk1.append(line)
                        split_idx = i + 1
                    else:
                        split_idx = i
                    break
                new_chunk1.append(line)
                new_chunk1_tokens += line_tokens
                split_idx = i + 1

            # 剩余的行作为第二个 chunk
            new_chunk2 = [line for line in combined_lines[split_idx:] if line.strip()]

            # 找出分割点的段落号
            chunk1_end_para = combined_start
            for line in new_chunk1:
                if line.startswith('['):
                    try:
                        chunk1_end_para = int(line[1:line.index(']')])
                    except:
                        pass

            chunk2_start_para = chunk1_end_para + 1
            for line in new_chunk2:
                if line.startswith('['):
                    try:
                        chunk2_start_para = int(line[1:line.index(']')])
                        break
                    except:
                        pass

            # 添加平分后的两个 chunk
            if new_chunk1:
                chunks.append((
                    '\n'.join(new_chunk1),
                    combined_start,
                    chunk1_end_para
                ))
            if new_chunk2:
                chunks.append((
                    '\n'.join(new_chunk2),
                    chunk2_start_para,
                    combined_end
                ))

            print(f"[SectionExtractor] 平分后: chunk1 {count_tokens(chunks[-2][0])} tokens, chunk2 {count_tokens(chunks[-1][0])} tokens")

    return chunks


def merge_chunk_results(chunks_results: List[List[SectionRange]], debug_file: str = None) -> List[SectionRange]:
    """合并多个 chunk 的分段结果，处理首尾残片"""

    debug_lines = ["# 分块合并 Debug\n"]

    if not chunks_results:
        return []

    if len(chunks_results) == 1:
        return chunks_results[0]

    # 输出各 chunk 的原始结果
    for i, sections in enumerate(chunks_results):
        debug_lines.append(f"\n## Chunk {i+1} 原始结果\n")
        for j, sec in enumerate(sections):
            flags = []
            if sec.is_start_fragment:
                flags.append("开头残片")
            if sec.is_end_fragment:
                flags.append("结尾残片")
            flag_str = f" **({', '.join(flags)})**" if flags else ""
            debug_lines.append(f"- 章节{j+1}: 段落 {sec.start}-{sec.end}{flag_str}\n")

    debug_lines.append("\n## 合并过程\n")

    final = []
    pending = None  # 上一个 chunk 的结尾残片

    for chunk_idx, sections in enumerate(chunks_results):
        if not sections:
            continue

        for sec_idx, sec in enumerate(sections):
            is_first = (sec_idx == 0)
            is_last = (sec_idx == len(sections) - 1)

            # 处理开头残片：与上一个 pending 合并
            if is_first and sec.is_start_fragment and pending:
                merged = SectionRange(
                    start=pending.start,
                    end=sec.end,
                    is_start_fragment=pending.is_start_fragment,
                    is_end_fragment=sec.is_end_fragment if is_last else False
                )
                debug_lines.append(f"- **合并**: 段落 {pending.start}-{pending.end} + 段落 {sec.start}-{sec.end} → 段落 {merged.start}-{merged.end}\n")
                if is_last and sec.is_end_fragment:
                    pending = merged
                    debug_lines.append(f"  - 合并结果仍是结尾残片，继续暂存\n")
                else:
                    final.append(merged)
                    pending = None
                continue

            # 先把之前的 pending 加入结果
            if pending:
                final.append(pending)
                debug_lines.append(f"- 暂存的段落 {pending.start}-{pending.end} 无法合并，直接加入结果\n")
                pending = None

            # 处理结尾残片：暂存等下一个 chunk
            if is_last and sec.is_end_fragment:
                pending = sec
                debug_lines.append(f"- **暂存**: 段落 {sec.start}-{sec.end} (结尾残片，等待下一个 chunk)\n")
            else:
                final.append(sec)
                debug_lines.append(f"- 加入: 段落 {sec.start}-{sec.end}\n")

    # 最后一个 chunk 的结尾残片
    if pending:
        final.append(pending)
        debug_lines.append(f"- 最后的暂存段落 {pending.start}-{pending.end} 加入结果\n")

    # 输出最终结果
    debug_lines.append("\n## 合并后最终结果\n")
    for i, sec in enumerate(final):
        debug_lines.append(f"- 章节{i+1}: 段落 {sec.start}-{sec.end}\n")

    # 写入 debug 文件
    if debug_file:
        with open(debug_file, 'w', encoding='utf-8') as f:
            f.writelines(debug_lines)
        print(f"[SectionExtractor] 合并 debug 已输出到: {debug_file}")

    return final


async def call_llm_pre_analysis(text_preview: str, debug_file: str = None) -> str:
    """调用 LLM 进行预分析，返回分段指导"""
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url
    )

    # Debug: 输出预分析 prompt 到文件
    if debug_file:
        with open(debug_file, 'w', encoding='utf-8') as f:
            f.write("# 预分析 Prompt Debug\n\n")
            f.write("## System Prompt\n\n")
            f.write("```\n")
            f.write(PRE_ANALYSIS_PROMPT)
            f.write("\n```\n\n")
            f.write("## User Message (文章前部预览)\n\n")
            f.write("```\n")
            f.write(text_preview)
            f.write("\n```\n")
        print(f"[SectionExtractor] 预分析 debug 已输出到: {debug_file}")

    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": PRE_ANALYSIS_PROMPT},
            {"role": "user", "content": text_preview}
        ],
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content
    print(f"[SectionExtractor] 预分析结果: {content}")
    return content


async def call_llm_segment(numbered_text: str, analysis_result: str, debug_file: str = None) -> List[SectionRange]:
    """调用 LLM 进行分段"""
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url
    )

    # 用预分析结果拼接 prompt
    system_prompt = SEGMENTATION_PROMPT_PART1 + analysis_result + SEGMENTATION_PROMPT_PART2

    # Debug: 输出实际 prompt 到文件
    if debug_file:
        with open(debug_file, 'w', encoding='utf-8') as f:
            f.write("# 分段 Prompt Debug\n\n")
            f.write("## System Prompt\n\n")
            f.write("```\n")
            f.write(system_prompt)
            f.write("\n```\n\n")
            f.write("## User Message (带编号的段落)\n\n")
            f.write("```\n")
            f.write(numbered_text)
            f.write("\n```\n")
        print(f"[SectionExtractor] Debug prompt 已输出到: {debug_file}")

    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": numbered_text}
        ],
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content

    # 解析 JSON
    try:
        data = json.loads(content)
        print(f"[SectionExtractor] LLM 返回: {type(data)}")

        # 提取数组
        items = None
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict):
            # 检查是否是单个分段对象（有 start 和 end 字段）
            if "start" in data and "end" in data:
                items = [data]  # 包装成数组
            else:
                # 尝试常见的 key
                for key in ["sections", "result", "data", "segments"]:
                    if key in data and isinstance(data[key], list):
                        items = data[key]
                        break
                # 如果没找到，遍历所有 key 找第一个数组
                if items is None:
                    for key in data:
                        if isinstance(data[key], list):
                            items = data[key]
                            break

        if items is None:
            print(f"[SectionExtractor] 无法提取数组: {content[:500]}")
            return []

    except json.JSONDecodeError as e:
        print(f"[SectionExtractor] JSON 解析失败: {e}, content: {content[:500]}")
        return []

    sections = []
    for item in items:
        # 确保 item 是字典
        if not isinstance(item, dict):
            print(f"[SectionExtractor] 跳过非字典项: {item}")
            continue

        start = item.get("start", 1)
        end = item.get("end", 1)

        # 校验: end 必须 >= start
        if end < start:
            print(f"[SectionExtractor] 跳过无效范围: start={start}, end={end}")
            continue

        sections.append(SectionRange(
            start=start,
            end=end,
            is_start_fragment=item.get("is_start_fragment", False),
            is_end_fragment=item.get("is_end_fragment", False)
        ))

    return sections


async def segment_article(text: str) -> SegmentationResult:
    """
    对文章进行分段，返回段落范围列表

    Args:
        text: 原始文章文本

    Returns:
        SegmentationResult: 包含分段列表和总段落数
    """
    # 添加段落编号
    numbered_text, total_paras = add_paragraph_numbers(text)
    print(f"[SectionExtractor] 文章共 {total_paras} 个段落")

    # 计算 token 数
    total_tokens = count_tokens(numbered_text)
    print(f"[SectionExtractor] 文章 {total_tokens} tokens")

    # 第一阶段：预分析 - 取前 8000 tokens 进行结构分析
    PRE_ANALYSIS_TOKENS = 8000
    preview_text = numbered_text
    if total_tokens > PRE_ANALYSIS_TOKENS:
        # 截取前部分用于预分析
        lines = numbered_text.split('\n')
        preview_lines = []
        preview_tokens = 0
        for line in lines:
            line_tokens = count_tokens(line)
            if preview_tokens + line_tokens > PRE_ANALYSIS_TOKENS:
                break
            preview_lines.append(line)
            preview_tokens += line_tokens
        preview_text = '\n'.join(preview_lines)

    print(f"[SectionExtractor] 预分析文本: {count_tokens(preview_text)} tokens")
    analysis_result = await call_llm_pre_analysis(preview_text)

    # 第二阶段：分段
    if total_tokens <= MAX_CHUNK_TOKENS:
        # 单次处理
        print("[SectionExtractor] 单次处理")
        sections = await call_llm_segment(numbered_text, analysis_result)
    else:
        # 分块处理
        chunks = chunk_numbered_text(numbered_text, MAX_CHUNK_TOKENS)
        print(f"[SectionExtractor] 分 {len(chunks)} 块处理")

        chunks_results = []
        for i, (chunk_text, start_para, end_para) in enumerate(chunks):
            print(f"[SectionExtractor] 处理第 {i+1} 块 (段落 {start_para}-{end_para})")
            sections = await call_llm_segment(chunk_text, analysis_result)
            chunks_results.append(sections)

        # 合并结果
        sections = merge_chunk_results(chunks_results)

    print(f"[SectionExtractor] 分段完成，共 {len(sections)} 个章节")
    for i, sec in enumerate(sections):
        flags = []
        if sec.is_start_fragment:
            flags.append("开头残片")
        if sec.is_end_fragment:
            flags.append("结尾残片")
        flag_str = f" ({', '.join(flags)})" if flags else ""
        print(f"  章节{i+1}: 段落 {sec.start}-{sec.end}{flag_str}")

    return SegmentationResult(
        sections=sections,
        total_paragraphs=total_paras,
        normalized_text=text  # 返回标准化后的文本供前端使用
    )
