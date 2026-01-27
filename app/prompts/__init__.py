"""Prompt 模板加载器"""
from typing import List, Tuple
from pathlib import Path
from functools import lru_cache

PROMPTS_DIR = Path(__file__).parent


@lru_cache(maxsize=10)
def load_prompt(style: str) -> Tuple[str, str]:
    """加载指定风格的 prompt 模板。

    Args:
        style: 风格名称 (apple, mckinsey, jiazi)

    Returns:
        (title_template, content_template)
    """
    filepath = PROMPTS_DIR / f"{style}.md"

    if not filepath.exists():
        raise ValueError(f"Prompt template not found: {style}")

    content = filepath.read_text(encoding="utf-8")

    # 按标记分割
    parts = content.split("---TITLE---")
    if len(parts) < 2:
        raise ValueError(f"Invalid template format: missing ---TITLE--- marker")

    after_title = parts[1]
    parts2 = after_title.split("---CONTENT---")
    if len(parts2) < 2:
        raise ValueError(f"Invalid template format: missing ---CONTENT--- marker")

    title_template = parts2[0].strip()
    content_template = parts2[1].strip()

    return title_template, content_template


def get_available_styles() -> List[str]:
    """获取所有可用的风格列表。"""
    styles = []
    for f in PROMPTS_DIR.glob("*.md"):
        styles.append(f.stem)
    return sorted(styles)
