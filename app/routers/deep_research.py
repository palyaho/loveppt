from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from app.services.deep_research import run_deep_research
from app.services.section_extractor import segment_article
from app.services.content_extractor import extract_all_sections
from app.models.schemas import ArticleSections
import asyncio
import json
import uuid

router = APIRouter(prefix="/api/research", tags=["research"])

# In-memory storage for research tasks
research_tasks = {}


class ResearchRequest(BaseModel):
    topic: str


class ResearchResponse(BaseModel):
    report: str
    sections: ArticleSections


@router.post("", response_model=ResearchResponse)
async def create_research(request: ResearchRequest):
    """Run deep research and extract sections."""
    try:
        # Run deep research
        report = await run_deep_research(request.topic)

        # Step 1: Segment the report
        segmentation_result = await segment_article(report)

        # Step 2: Extract content from segments
        sections = await extract_all_sections(
            text=report,
            ranges=segmentation_result.sections,
            title=request.topic
        )

        return ResearchResponse(report=report, sections=sections)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start")
async def start_research(request: ResearchRequest):
    """Start a deep research task and return task ID for streaming."""
    task_id = str(uuid.uuid4())
    research_tasks[task_id] = {
        "status": "pending",
        "topic": request.topic,
        "progress": 0,
        "step": "初始化",
        "report": None,
        "sections": None,
        "error": None
    }

    # Start background task
    asyncio.create_task(run_research_task(task_id, request.topic))

    return {"task_id": task_id}


async def run_research_task(task_id: str, topic: str):
    """Run the research task in background."""
    try:
        # Step 1: Deep research (60%)
        research_tasks[task_id]["status"] = "processing"
        research_tasks[task_id]["step"] = "正在进行深度研究..."
        research_tasks[task_id]["progress"] = 0.1

        report = await run_deep_research(topic)
        research_tasks[task_id]["report"] = report
        research_tasks[task_id]["progress"] = 0.6

        # Step 2: Segment the report (20%)
        research_tasks[task_id]["step"] = "正在分段..."
        research_tasks[task_id]["progress"] = 0.65

        segmentation_result = await segment_article(report)
        research_tasks[task_id]["progress"] = 0.8

        # Step 3: Extract sections (20%)
        research_tasks[task_id]["step"] = "正在提取内容..."
        research_tasks[task_id]["progress"] = 0.85

        sections = await extract_all_sections(
            text=report,
            ranges=segmentation_result.sections,
            title=topic
        )

        research_tasks[task_id]["sections"] = sections.model_dump()
        research_tasks[task_id]["status"] = "completed"
        research_tasks[task_id]["step"] = "完成"
        research_tasks[task_id]["progress"] = 1.0

    except Exception as e:
        research_tasks[task_id]["status"] = "failed"
        research_tasks[task_id]["error"] = str(e)


@router.get("/stream/{task_id}")
async def stream_research_progress(task_id: str):
    """Stream research progress via SSE."""
    if task_id not in research_tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    async def event_generator():
        while True:
            if task_id not in research_tasks:
                break

            task = research_tasks[task_id]
            yield {
                "event": "progress",
                "data": json.dumps({
                    "status": task["status"],
                    "step": task["step"],
                    "progress": task["progress"],
                    "error": task["error"]
                })
            }

            if task["status"] in ["completed", "failed"]:
                break

            await asyncio.sleep(0.5)

    return EventSourceResponse(event_generator())


@router.get("/result/{task_id}")
async def get_research_result(task_id: str):
    """Get research result."""
    if task_id not in research_tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    task = research_tasks[task_id]

    if task["status"] == "failed":
        raise HTTPException(status_code=500, detail=task["error"])

    if task["status"] != "completed":
        raise HTTPException(status_code=400, detail="Task not completed yet")

    return {
        "report": task["report"],
        "sections": task["sections"]
    }
