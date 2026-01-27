import httpx
from readability import Document
import re


async def fetch_url_content(url: str) -> str:
    """Fetch and extract main content from a URL."""
    async with httpx.AsyncClient(follow_redirects=True, timeout=30.0) as client:
        response = await client.get(url, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })
        response.raise_for_status()
        html = response.text

    doc = Document(html)
    title = doc.title()
    content = doc.summary()

    # Clean HTML tags and normalize whitespace
    text = re.sub(r'<[^>]+>', '\n', content)
    # Remove URLs
    text = remove_urls(text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    text = text.strip()

    return f"# {title}\n\n{text}"


def remove_urls(text: str) -> str:
    """Remove URLs from text."""
    # Remove URLs (http, https, ftp)
    text = re.sub(r'https?://[^\s<>"{}|\\^`\[\]]+', '', text)
    text = re.sub(r'ftp://[^\s<>"{}|\\^`\[\]]+', '', text)
    # Remove www. URLs without protocol
    text = re.sub(r'www\.[^\s<>"{}|\\^`\[\]]+', '', text)
    return text


def parse_text_content(text: str) -> str:
    """Clean and normalize text content."""
    # Normalize line breaks
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    # Remove URLs
    text = remove_urls(text)
    # Remove excessive whitespace
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    return text.strip()


async def parse_article(input_type: str, content: str) -> str:
    """Parse article from various input types."""
    if input_type == "url":
        return await fetch_url_content(content)
    else:  # text or deep_research result
        return parse_text_content(content)
