from openai import AsyncOpenAI
from app.config import get_settings


async def run_deep_research(topic: str) -> str:
    """Run OpenAI Deep Research on a topic and return a structured report."""
    settings = get_settings()
    client = AsyncOpenAI(api_key=settings.openai_api_key)

    response = await client.responses.create(
        model="o3-deep-research",
        input=f"""Research the following topic thoroughly and create a comprehensive,
well-structured report with clear sections and subsections. Include relevant data,
statistics, and key findings. The report should be suitable for creating a
professional presentation.

Topic: {topic}

Please structure the report with:
1. Executive Summary
2. Key Findings (with data points)
3. Detailed Analysis (multiple sections)
4. Conclusions and Implications

Use markdown formatting with clear headers for each section.""",
        tools=[{"type": "web_search_preview"}]
    )

    return response.output_text
