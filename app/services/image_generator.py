import httpx
import asyncio
from typing import List, Tuple
from datetime import datetime, timezone
from app.models.schemas import Section
from app.config import get_settings
from app.prompts import load_prompt
from pathlib import Path
import base64


def build_content_text(section: Section, style: str) -> str:
    """根据 Section 构建内容文本。"""
    content_parts = []

    # 标题
    if style == "mckinsey":
        content_parts.append(f"【页面标题】{section.title}")
    elif style == "jiazi":
        content_parts.append(f"【结论型标题】{section.title}")
    else:  # apple
        content_parts.append(f"【标题】{section.title}")

    # 摘要/洞察
    if section.summary:
        if style == "jiazi":
            content_parts.append(f"【一句话洞察】（15-25字，判断式表述）\n{section.summary}")
        elif style == "mckinsey":
            content_parts.append(f"【核心洞察】{section.summary}")
        else:
            content_parts.append(f"【总结】{section.summary}")

    # 关键要点
    if section.key_points:
        points = "\n".join(f"• {p}" for p in section.key_points[:6])
        if style == "jiazi":
            content_parts.append(f"【关键要点】（每条≤12字，层层递进）\n{points}")
        else:
            content_parts.append(f"【关键要点】\n{points}")

    # 数据亮点
    if section.data_highlights:
        if style == "jiazi":
            data = "\n".join(f"📊 {d}" for d in section.data_highlights)
            content_parts.append(f"【数据/证据支持】\n{data}")
        else:
            data = "\n".join(f"• {d}" for d in section.data_highlights)
            content_parts.append(f"【数据支撑】\n{data}")

    # 引用观点
    if section.quotes:
        quotes = "\n".join(f'"{q}"' for q in section.quotes[:2])
        if style == "jiazi":
            content_parts.append(f"【核心观点】\n{quotes}")
        else:
            content_parts.append(f"【重要观点】\n{quotes}")

    # 案例 (仅 Apple 风格)
    if section.examples and style == "apple":
        examples = "\n".join(f"→ {e}" for e in section.examples)
        content_parts.append(f"【案例】\n{examples}")

    # 技术细节
    if section.technical_details:
        if style == "jiazi":
            tech = "\n".join(f"🔧 {t}" for t in section.technical_details)
            content_parts.append(f"【技术路径】\n{tech}")
        elif style == "apple":
            tech = "\n".join(f"🔧 {t}" for t in section.technical_details)
            content_parts.append(f"【技术细节】\n{tech}")

    # 背景 (仅 Apple 风格)
    if section.context and style == "apple":
        content_parts.append(f"【背景】{section.context}")

    # 原文参考
    if section.full_content:
        content_parts.append(f"【原文参考】\n{section.full_content}")

    return "\n\n".join(content_parts)


def build_prompt_from_section(
    section: Section,
    aspect_ratio: str,
    is_title: bool = False,
    style: str = "apple",
    subtitle: str = "",
    author: str = "",
    date: str = "",
    custom_title_prompt: str = None,
    custom_content_prompt: str = None
) -> str:
    """根据风格和 Section 构建完整的 Gemini prompt。"""
    orientation = "横向 (landscape)" if aspect_ratio == "16:9" else "纵向 (portrait)"

    # 加载模板
    title_template, content_template = load_prompt(style)

    # 使用自定义模板（如果提供）
    if custom_title_prompt:
        title_template = custom_title_prompt
    if custom_content_prompt:
        content_template = custom_content_prompt

    if is_title:
        # 封面页
        return title_template.format(
            title=section.title,
            subtitle=subtitle or "",
            author=author or "",
            date=date or "",
            aspect_ratio=aspect_ratio,
            orientation=orientation
        )
    else:
        # 内容页
        content_text = build_content_text(section, style)
        return content_template.format(
            content=content_text,
            aspect_ratio=aspect_ratio,
            orientation=orientation
        )


def get_primary_api() -> Tuple[str, str]:
    """
    根据配置和时间确定主要和备用 API。
    返回 (primary_api, fallback_api)

    策略：
    - "neko": 始终使用 Neko 优先
    - "google": 始终使用 Google 优先
    - "auto": 北美白天(UTC 14:00-06:00)用 Neko，其他时间用 Google
    """
    # 尝试从 admin 路由获取运行时设置
    try:
        from app.routers.admin import get_image_api_priority
        priority = get_image_api_priority().lower()
    except ImportError:
        settings = get_settings()
        priority = settings.image_api_priority.lower()

    if priority == "neko":
        return ("neko", "google")
    elif priority == "google":
        return ("google", "neko")
    else:  # auto
        # 获取当前 UTC 时间
        utc_hour = datetime.now(timezone.utc).hour
        # 北美白天大约是 UTC 14:00 - 06:00 (次日)
        # 即 UTC 14-23 或 0-6 时，使用 Neko（避开 Google 高峰）
        is_na_daytime = utc_hour >= 14 or utc_hour < 6
        if is_na_daytime:
            return ("neko", "google")
        else:
            return ("google", "neko")


async def call_neko_api(prompt: str, aspect_ratio: str, image_size: str) -> bytes:
    """调用 Neko API 生成图片，返回图片字节数据。"""
    settings = get_settings()
    api_url = f"{settings.neko_base_url}/v1beta/models/gemini-3-pro-image-preview-thinking:generateContent"

    request_body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE", "TEXT"],
            "imageConfig": {
                "aspectRatio": aspect_ratio,
                "imageSize": image_size
            }
        }
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.neko_api_key}"
    }

    async with httpx.AsyncClient(timeout=180.0) as client:
        response = await client.post(api_url, json=request_body, headers=headers)

        if response.status_code != 200:
            error_text = response.text
            raise ValueError(f"Neko API 错误 {response.status_code}: {error_text[:200]}")

        result = response.json()

    # 提取图片数据
    image_data = None
    candidates = result.get("candidates", [])
    if candidates:
        content = candidates[0].get("content", {})
        parts = content.get("parts", [])
        for part in parts:
            if "inlineData" in part:
                image_data = part["inlineData"].get("data")
                break

    if not image_data:
        raise ValueError("Neko API 响应中没有图片")

    return base64.b64decode(image_data)


async def call_google_api(prompt: str, aspect_ratio: str, image_size: str) -> bytes:
    """调用 Google Gemini API 生成图片，返回图片字节数据。"""
    settings = get_settings()

    # Google API endpoint - 使用 gemini-3-pro-image-preview 模型（支持 aspectRatio 和 4K）
    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3-pro-image-preview:generateContent?key={settings.google_api_key}"

    # image_size: "1024" -> "1K", "2048" -> "2K", "4096" -> "4K"
    size_to_label = {"1024": "1K", "2048": "2K", "4096": "4K"}
    image_size_label = size_to_label.get(image_size, "4K")

    request_body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE", "TEXT"],
            "imageConfig": {
                "aspectRatio": aspect_ratio,
                "imageSize": image_size_label
            }
        }
    }

    headers = {"Content-Type": "application/json"}

    async with httpx.AsyncClient(timeout=180.0) as client:
        response = await client.post(api_url, json=request_body, headers=headers)

        if response.status_code != 200:
            error_text = response.text
            raise ValueError(f"Google API 错误 {response.status_code}: {error_text[:200]}")

        result = response.json()

    # 提取图片数据
    image_data = None
    candidates = result.get("candidates", [])
    if candidates:
        content = candidates[0].get("content", {})
        parts = content.get("parts", [])
        for part in parts:
            if "inlineData" in part:
                image_data = part["inlineData"].get("data")
                break

    if not image_data:
        raise ValueError("Google API 响应中没有图片")

    return base64.b64decode(image_data)


async def generate_slide_from_section(
    section: Section,
    aspect_ratio: str,
    task_id: str,
    slide_index: int,
    resolution: str = "4K",
    is_title: bool = False,
    style: str = "apple",
    max_retries: int = 2,
    subtitle: str = "",
    author: str = "",
    date: str = "",
    custom_title_prompt: str = None,
    custom_content_prompt: str = None
) -> Path:
    """
    从 Section 生成幻灯片图片。
    先尝试主要 API，失败后切换到备用 API 重试。
    """
    settings = get_settings()
    prompt = build_prompt_from_section(
        section, aspect_ratio, is_title, style, subtitle, author, date,
        custom_title_prompt, custom_content_prompt
    )

    # resolution: "1K" -> 1024, "2K" -> 2048, "4K" -> 4096
    size_map = {"1K": "1024", "2K": "2048", "4K": "4096"}
    image_size = size_map.get(resolution, "4096")

    primary_api, fallback_api = get_primary_api()
    print(f"[ImageGen] 开始生成 slide_{slide_index} ({aspect_ratio}), style={style}, 主API={primary_api}")

    api_funcs = {
        "neko": call_neko_api,
        "google": call_google_api
    }

    last_error = None

    # 尝试主要 API
    for attempt in range(max_retries):
        try:
            if attempt > 0:
                wait_time = 5 * (2 ** attempt)
                print(f"[ImageGen] {primary_api} 第 {attempt + 1} 次重试，等待 {wait_time} 秒...")
                await asyncio.sleep(wait_time)

            image_bytes = await api_funcs[primary_api](prompt, aspect_ratio, image_size)
            print(f"[ImageGen] {primary_api} 成功生成 slide_{slide_index}")
            break

        except Exception as e:
            last_error = e
            error_str = str(e)
            print(f"[ImageGen] {primary_api} 尝试 {attempt + 1}/{max_retries} 失败: {error_str[:100]}")

            # 检查是否是可重试的错误
            if "503" in error_str or "overloaded" in error_str.lower() or "UNAVAILABLE" in error_str:
                if attempt < max_retries - 1:
                    continue
            elif attempt < max_retries - 1:
                continue
    else:
        # 主要 API 所有重试都失败，尝试备用 API
        print(f"[ImageGen] {primary_api} 失败，切换到 {fallback_api}")

        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    wait_time = 5 * (2 ** attempt)
                    print(f"[ImageGen] {fallback_api} 第 {attempt + 1} 次重试，等待 {wait_time} 秒...")
                    await asyncio.sleep(wait_time)

                image_bytes = await api_funcs[fallback_api](prompt, aspect_ratio, image_size)
                print(f"[ImageGen] {fallback_api} 成功生成 slide_{slide_index}")
                break

            except Exception as e:
                last_error = e
                error_str = str(e)
                print(f"[ImageGen] {fallback_api} 尝试 {attempt + 1}/{max_retries} 失败: {error_str[:100]}")

                if "503" in error_str or "overloaded" in error_str.lower() or "UNAVAILABLE" in error_str:
                    if attempt < max_retries - 1:
                        continue
                elif attempt < max_retries - 1:
                    continue
        else:
            # 两个 API 都失败了
            raise ValueError(f"所有 API 都失败: {last_error}")

    # 保存图片
    output_dir = settings.output_dir / task_id
    output_dir.mkdir(parents=True, exist_ok=True)

    ar_suffix = aspect_ratio.replace(":", "x")
    filename = f"slide_{slide_index:02d}_{ar_suffix}.png"
    filepath = output_dir / filename

    filepath.write_bytes(image_bytes)
    print(f"[ImageGen] 完成 slide_{slide_index} ({aspect_ratio}), 保存到 {filepath}")
    return filepath


async def generate_all_slides_from_sections(
    sections: List[Section],
    title: str,
    aspect_ratios: List[str],
    task_id: str,
    resolution: str = "4K",
    style: str = "apple",
    progress_callback=None,
    slide_callback=None,
    show_cover: bool = True,
    subtitle: str = "",
    author: str = "",
    date: str = "",
    custom_title_prompt: str = None,
    custom_content_prompt: str = None
) -> List[dict]:
    """从 Sections 直接生成所有幻灯片。"""
    results = []

    # 构建所有 sections
    all_sections = []
    if show_cover:
        # 创建标题 section
        title_section = Section(
            title=title,
            key_points=[],
            data_highlights=[],
            quotes=[],
            examples=[],
            technical_details=[],
            context="",
            summary=""
        )
        all_sections.append(title_section)

    all_sections.extend(sections)
    total_tasks = len(all_sections) * len(aspect_ratios)
    completed = 0

    failed_slides = []

    for i, section in enumerate(all_sections):
        for ar in aspect_ratios:
            if progress_callback:
                await progress_callback(
                    step=f"生成第 {i+1}/{len(all_sections)} 页 ({ar})",
                    progress=completed / total_tasks
                )

            # Determine if this is the title slide
            is_title = show_cover and (i == 0)

            try:
                filepath = await generate_slide_from_section(
                    section=section,
                    aspect_ratio=ar,
                    task_id=task_id,
                    slide_index=i,
                    resolution=resolution,
                    is_title=is_title,
                    style=style,
                    subtitle=subtitle if is_title else "",
                    author=author if is_title else "",
                    date=date if is_title else "",
                    custom_title_prompt=custom_title_prompt,
                    custom_content_prompt=custom_content_prompt
                )

                slide_data = {
                    "section_index": i,
                    "section_title": section.title,
                    "aspect_ratio": ar,
                    "image_path": str(filepath),
                    "image_url": f"/output/{task_id}/{filepath.name}"
                }
                results.append(slide_data)

                # Notify about completed slide for real-time updates
                if slide_callback:
                    await slide_callback(slide_data)

            except Exception as e:
                print(f"[Generate] Slide {i+1} ({ar}) failed: {e}")
                failed_slides.append({
                    "section_index": i,
                    "section_title": section.title,
                    "aspect_ratio": ar,
                    "error": str(e)
                })
                # Continue to next slide instead of failing entire task

            completed += 1

    # If all slides failed, raise an error
    if len(results) == 0 and len(failed_slides) > 0:
        raise Exception(f"所有页面生成失败: {failed_slides[0]['error']}")

    return results
