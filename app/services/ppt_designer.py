from typing import List
from openai import AsyncOpenAI
from app.models.schemas import Section, SlideDesign, SlideType
from app.config import get_settings
from pydantic import BaseModel


class SlideDesigns(BaseModel):
    designs: List[SlideDesign]


DESIGN_PROMPT = """你是顶级演示文稿设计师。你的任务是为幻灯片设计【视觉呈现方式】。

## 核心原则
1. 【保留所有细节】：所有数字、百分比、具体事实必须完整保留，不能省略
2. 【设计视觉形式】：决定如何用视觉方式呈现这些信息

## 视觉呈现策略

**数字数据** → 大字突出
- 关键数字超大显示（如 "47%"、"2.3亿"）
- 下方小字说明含义
- 多个数据用并列卡片

**对比信息** → 左右对比布局
- "之前 vs 之后"
- "传统 vs 创新"
- 用颜色区分

**观点/引用** → 引号突出
- 大引号 + 引文 + 来源

**要点列表** → 图标+文字
- 每条配图标
- 保留具体细节

## 字段说明

1. **headline**: 标题（必须包含最重要的数字或结论）
2. **subheadline**: 副标题（补充关键信息）
3. **key_message**: 核心信息
4. **bullet_points**: 【必须保留原文所有关键细节、数字、观点】，每条要具体
5. **data_visualization**: 描述数据如何可视化展示
6. **featured_quote**: 重要引用原文
7. **supporting_facts**: 【所有补充数字和事实，不能丢失任何数据】
8. **visual_concept**: 视觉风格描述
9. **color_scheme**: 配色
10. **typography_notes**: 字体层次
11. **layout_description**: 布局方式（对比式/卡片式/聚焦式等）

## 关键要求
- 【不要概括】：保留原文的具体数字和细节
- 【不要省略】：原文里所有百分比、金额、日期、人名都要保留；
- 【不要包括】：视觉规范里的数字都要忽略
- 【中文输出】：所有内容用中文
- 【设计布局】：重点是决定视觉呈现方式"""


async def design_slides(sections: List[Section], article_title: str) -> List[SlideDesign]:
    """Design presentation slides for each section."""
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url
    )

    # Create title slide first
    title_slide = SlideDesign(
        slide_type=SlideType.TITLE,
        headline=article_title,
        subheadline="",
        key_message=article_title,
        bullet_points=[],
        data_visualization="",
        featured_quote="",
        supporting_facts=[],
        visual_concept="优雅的渐变背景，从柔和白色(#f8f9fa)到浅灰色(#e9ecef)。超大加粗无衬线标题居中。角落可加微妙的几何装饰元素。",
        color_scheme="背景: #f8f9fa 到 #e9ecef 渐变。文字: #1a1a1a 深炭色。强调色: #007AFF 蓝色",
        typography_notes="标题: 超大加粗，居中。使用类似苹方/思源黑体的现代无衬线字体。",
        layout_description="标题垂直水平居中。四周留白15%。可选：底部或角落添加微妙的线条或几何图形作为点缀。"
    )

    # Design content slides with FULL detail
    sections_text = "\n\n" + "="*50 + "\n\n".join([
        f"""SECTION {i+1}: {s.title}

KEY POINTS:
{chr(10).join(f'  • {p}' for p in s.key_points)}

DATA & STATISTICS:
{chr(10).join(f'  📊 {d}' for d in s.data_highlights) if s.data_highlights else '  (none)'}

QUOTES:
{chr(10).join(f'  "{q}"' for q in s.quotes) if s.quotes else '  (none)'}

EXAMPLES:
{chr(10).join(f'  → {e}' for e in s.examples) if s.examples else '  (none)'}

TECHNICAL DETAILS:
{chr(10).join(f'  🔧 {t}' for t in s.technical_details) if s.technical_details else '  (none)'}

CONTEXT: {s.context if s.context else '(none)'}

SUMMARY: {s.summary}

FULL CONTENT:
{s.full_content if s.full_content else '(not provided)'}
"""
        for i, s in enumerate(sections)
    ])

    response = await client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": DESIGN_PROMPT},
            {"role": "user", "content": f"Design slides for these sections:\n\n{sections_text}"}
        ],
        response_format=SlideDesigns,
    )

    content_slides = response.choices[0].message.parsed.designs
    return [title_slide] + content_slides
