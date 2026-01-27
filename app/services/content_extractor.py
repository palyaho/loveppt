from openai import AsyncOpenAI
from app.models.schemas import Section, SectionRange, ArticleSections
from app.config import get_settings
from typing import List

# 内容提取 Prompt
CONTENT_EXTRACTION_PROMPT = """你是内容提取专家。请从这段文本中提取丰富的结构化内容，用于生成 PPT。

## 输出字段

1. **title**: 章节标题（简洁有力，中文）
2. **key_points**: 核心要点列表（5-8个，每个是完整句子，包含具体数字/名称/事实）
3. **data_highlights**: 数据亮点列表（所有重要数字：营收、增长率、市场规模、用户数等）
4. **quotes**: 重要引用/观点（人物说的话、核心论断）
5. **examples**: 具体案例（实际例子、应用场景）
6. **technical_details**: 技术细节/专业术语（技术名词、方法论、框架名称）
7. **context**: 背景说明（1-2句话概括背景）
8. **summary**: 总结摘要（2-3句话概括核心内容和意义）

## 提取原则

### 要点 key_points（最重要！）
- **必须提取 5-8 个要点**，宁多勿少
- 每个要点是完整的一句话
- 必须包含具体信息：数字、公司名、人名、产品名、时间点
- ❌ 错误："公司发展很快"
- ✅ 正确："字节跳动2024年营收同比增长45%，达到1200亿美元"

### 数据亮点 data_highlights
- 提取所有重要数字
- 格式：简短描述+数字，如 "融资额100亿美元"、"增长率达35%"

### 引用 quotes
- 提取人物的直接引语或核心观点
- 保留原意，可适当精简

### 案例 examples
- 提取具体的应用场景、实际例子
- 说明是什么情况、怎么做的、结果如何

### 技术细节 technical_details
- 提取所有技术术语、方法论、框架名称
- 如：套壳、资产封装、Agentic Model、Memory Model

## 示例

输入：
```
2023年，大家都在做UI套壳，卖的是信息差。到了2025年，Workflow套壳使AI塞进业务流程。2026年出现"资产封装"，将业务know-how积累为核心资产。Sam Altman表示："未来的AI将是原生记忆型的。"
```

输出：
- title: "从套壳到资产封装的演进"
- key_points: ["2023年UI套壳盛行，信息差带来商业机会", "2025年Workflow套壳将AI塞进业务流程", "2026年出现资产封装，know-how成为核心资产"]
- data_highlights: ["2023年至2025年套壳模式演进", "2026年资产封装成为主流"]
- quotes: ["未来的AI将是原生记忆型的 - Sam Altman"]
- examples: ["2023年商业机会在于造轮子，比拼UI和Prompt调整"]
- technical_details: ["UI套壳", "Workflow套壳", "资产封装", "原生记忆"]
- context: "AI从2023到2026年经历了商业模式的重大转变"
- summary: "AI商业模式从简单的UI套壳，演进到Workflow集成，最终发展为资产封装模式，核心竞争力从信息差转向know-how积累。"

请尽可能丰富地提取内容！"""


def get_default_extraction_prompt() -> str:
    """返回默认的内容提取 prompt"""
    return CONTENT_EXTRACTION_PROMPT


def split_to_paragraphs(text: str) -> List[str]:
    """将文本拆分成段落列表（包含空行，保持行号对应）"""
    lines = text.split('\n')
    return [line.strip() for line in lines]


def get_section_text(text: str, section_range: SectionRange) -> str:
    """根据段落范围从原文提取章节文本"""
    paragraphs = split_to_paragraphs(text)
    # 段落号是 1-based，转换为 0-based 索引
    start_idx = section_range.start - 1
    end_idx = section_range.end  # end 是 inclusive，所以不需要 -1
    # 提取范围内的段落，过滤空行后拼接
    section_paras = [p for p in paragraphs[start_idx:end_idx] if p]
    return '\n\n'.join(section_paras)


async def extract_section_content(section_text: str, custom_prompt: str = None) -> Section:
    """
    提取单个章节的 PPT 核心信息

    Args:
        section_text: 章节原文
        custom_prompt: 自定义提取prompt（可选）

    Returns:
        Section: 结构化的章节内容
    """
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url
    )

    prompt = custom_prompt if custom_prompt else CONTENT_EXTRACTION_PROMPT

    response = await client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": section_text}
        ],
        response_format=Section,
    )

    section = response.choices[0].message.parsed
    section.full_content = section_text

    return section


async def extract_all_sections(
    text: str,
    ranges: List[SectionRange],
    title: str = "",
    custom_prompt: str = None
) -> ArticleSections:
    """
    批量提取所有章节的核心信息

    Args:
        text: 文章原文
        ranges: 用户确认的分段范围列表
        title: 文章标题（可选）
        custom_prompt: 自定义提取prompt（可选）

    Returns:
        ArticleSections: 包含所有章节结构化内容
    """
    print(f"[ContentExtractor] 开始提取 {len(ranges)} 个章节的内容")
    if custom_prompt:
        print(f"[ContentExtractor] 使用自定义 prompt")

    sections = []
    for i, section_range in enumerate(ranges):
        # 提取章节文本
        section_text = get_section_text(text, section_range)
        if not section_text.strip():
            print(f"[ContentExtractor] 章节 {i+1} 为空，跳过")
            continue

        print(f"[ContentExtractor] 提取第 {i+1} 章 (段落 {section_range.start}-{section_range.end})...")

        # 调用 LLM 提取内容
        section = await extract_section_content(section_text, custom_prompt)
        section.start_para = section_range.start
        section.end_para = section_range.end

        sections.append(section)
        print(f"  → {section.title} ({len(section.key_points)} 要点, {len(section.data_highlights)} 数据)")

    # 如果没有提供标题，从第一章提取
    if not title and sections:
        title = sections[0].title

    print(f"[ContentExtractor] 内容提取完成，共 {len(sections)} 个章节")

    return ArticleSections(title=title, sections=sections)
