from typing import Dict, Optional
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.models.schemas import GenerateRequest, GenerationProgress, TaskResult, GeneratedSlide, Section
from app.services.image_generator import generate_all_slides_from_sections
from app.prompts import load_prompt, get_available_styles
from app.config import get_settings
from app.database import get_db, async_session
from app.models.user import User, Generation
from app.auth import get_current_user
import uuid
import asyncio
import json

router = APIRouter(prefix="/api/generate", tags=["generate"])

# In-memory task storage (use Redis in production)
tasks: Dict[str, GenerationProgress] = {}
task_results: Dict[str, TaskResult] = {}
# 存储任务对应的用户ID
task_user_map: Dict[str, str] = {}


@router.post("", response_model=dict)
async def start_generation(
    request: GenerateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Start PPT generation task. Requires authentication."""
    # 计算需要消耗的张数（根据是否包含封面页）
    slide_count = len(request.sections) + (1 if request.show_cover else 0)

    # 检查余额
    if user.balance < slide_count:
        raise HTTPException(
            status_code=402,
            detail=f"余额不足，需要 {slide_count} 张，当前余额 {user.balance} 张"
        )
    # 预扣余额
    user.balance -= slide_count
    user.total_used += slide_count
    await db.commit()

    task_id = str(uuid.uuid4())

    tasks[task_id] = GenerationProgress(
        task_id=task_id,
        status="pending",
        current_step="初始化",
        progress=0.0
    )

    # 记录任务对应的用户
    task_user_map[task_id] = user.id

    # Start background task
    asyncio.create_task(run_generation(task_id, request, user.id, slide_count))

    return {"task_id": task_id, "slide_count": slide_count}


async def run_generation(task_id: str, request: GenerateRequest, user_id: str, slide_count: int):
    """Run the generation process - directly from sections to Gemini."""
    try:
        print(f"[Generate] 开始生成任务 {task_id}, style={request.style}, sections={len(request.sections)}")
        tasks[task_id].status = "processing"
        tasks[task_id].current_step = "准备生成幻灯片"
        tasks[task_id].progress = 0.05

        # Progress callback
        async def progress_callback(step: str, progress: float):
            tasks[task_id].current_step = step
            tasks[task_id].progress = 0.05 + (progress * 0.95)

        # Slide completed callback for real-time updates
        async def slide_callback(slide_data: dict):
            slide = GeneratedSlide(**slide_data)
            tasks[task_id].completed_slides.append(slide)

        # 直接从 sections 生成图片
        results = await generate_all_slides_from_sections(
            sections=request.sections,
            title=request.title,
            aspect_ratios=request.aspect_ratios,
            task_id=task_id,
            resolution=request.resolution,
            style=request.style,
            progress_callback=progress_callback,
            slide_callback=slide_callback,
            show_cover=request.show_cover,
            subtitle=request.subtitle,
            author=request.author,
            date=request.date,
            custom_title_prompt=request.custom_title_prompt,
            custom_content_prompt=request.custom_content_prompt
        )

        # Store results
        slides = [GeneratedSlide(**r) for r in results]
        total_sections = len(request.sections) + (1 if request.show_cover else 0)
        expected_slides = total_sections

        # Calculate how many slides actually generated (count unique section_index)
        actual_slide_count = len(set(s.section_index for s in slides))

        task_results[task_id] = TaskResult(
            task_id=task_id,
            title=request.title,
            slides=slides,
            total_sections=actual_slide_count
        )

        tasks[task_id].status = "completed"
        tasks[task_id].progress = 1.0
        tasks[task_id].current_step = "完成"
        tasks[task_id].completed_slides = slides

        # Refund balance for failed slides
        failed_count = expected_slides - actual_slide_count
        if failed_count > 0:
            async with async_session() as db:
                result = await db.execute(select(User).where(User.id == user_id))
                user = result.scalar_one_or_none()
                if user:
                    user.balance += failed_count
                    await db.commit()
                    print(f"[Generate] 退还 {failed_count} 张额度（部分生成失败）")

        # 记录生成历史
        async with async_session() as db:
            # 将 sections 序列化为 JSON
            sections_data = [s.model_dump() for s in request.sections]
            generation = Generation(
                user_id=user_id,
                task_id=task_id,
                title=request.title,
                style=request.style,
                slide_count=actual_slide_count,  # 只记录实际成功的数量
                sections_json=json.dumps(sections_data, ensure_ascii=False),
            )
            db.add(generation)
            await db.commit()

    except Exception as e:
        import traceback
        print(f"[Generate] 任务 {task_id} 失败: {e}")
        traceback.print_exc()
        tasks[task_id].status = "failed"
        tasks[task_id].error = str(e)

        # Check if any slides were already generated
        already_generated = len(tasks[task_id].completed_slides) if tasks[task_id].completed_slides else 0
        actual_slide_count = len(set(s.section_index for s in tasks[task_id].completed_slides)) if tasks[task_id].completed_slides else 0

        # 生成失败时退还未成功部分的余额
        refund_count = slide_count - actual_slide_count
        async with async_session() as db:
            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            if user and refund_count > 0:
                user.balance += refund_count
                user.total_used -= refund_count
                await db.commit()
                print(f"[Generate] 退还 {refund_count} 张额度（任务失败）")

            # 如果有部分成功的slides，保存结果
            if actual_slide_count > 0:
                task_results[task_id] = TaskResult(
                    task_id=task_id,
                    title=request.title,
                    slides=tasks[task_id].completed_slides,
                    total_sections=actual_slide_count
                )
                # 保存到数据库
                sections_data = [s.model_dump() for s in request.sections]
                generation = Generation(
                    user_id=user_id,
                    task_id=task_id,
                    title=request.title,
                    style=request.style,
                    slide_count=actual_slide_count,
                    sections_json=json.dumps(sections_data, ensure_ascii=False),
                )
                db.add(generation)
                await db.commit()
                tasks[task_id].status = "partial"  # Mark as partial success


@router.get("/stream/{task_id}")
async def stream_progress(task_id: str):
    """Stream generation progress via SSE."""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    async def event_generator():
        while True:
            if task_id not in tasks:
                break

            progress = tasks[task_id]
            yield {
                "event": "progress",
                "data": progress.model_dump_json()
            }

            if progress.status in ["completed", "failed"]:
                break

            await asyncio.sleep(0.5)

    return EventSourceResponse(event_generator())


@router.get("/result/{task_id}", response_model=TaskResult)
async def get_result(task_id: str, db: AsyncSession = Depends(get_db)):
    """Get generation result."""
    # First check in-memory cache
    if task_id in task_results:
        return task_results[task_id]

    # Check if task failed
    if task_id in tasks and tasks[task_id].status == "failed":
        raise HTTPException(status_code=500, detail=tasks[task_id].error)

    # Try to load from filesystem for historical tasks
    settings = get_settings()
    output_dir = settings.output_dir / task_id

    if not output_dir.exists():
        raise HTTPException(status_code=404, detail="Result not found")

    # Get generation record from database for title
    result = await db.execute(
        select(Generation).where(Generation.task_id == task_id)
    )
    generation = result.scalar_one_or_none()
    title = generation.title if generation else "历史记录"

    # Scan output directory for slides
    slides = []
    import re
    for file in sorted(output_dir.glob("slide_*.png")):
        # Parse filename: slide_XX_XXxXX.png
        match = re.match(r'slide_(\d+)_(\d+)x(\d+)\.png', file.name)
        if match:
            section_index = int(match.group(1))
            ar_w, ar_h = match.group(2), match.group(3)
            aspect_ratio = f"{ar_w}:{ar_h}" if ar_w == "16" else f"{ar_h}:{ar_w}"

            # Determine section title
            if section_index == 0:
                section_title = title
            else:
                section_title = f"第 {section_index} 页"

            slides.append(GeneratedSlide(
                section_index=section_index,
                section_title=section_title,
                aspect_ratio=aspect_ratio,
                image_path=str(file),
                image_url=f"/output/{task_id}/{file.name}"
            ))

    if not slides:
        raise HTTPException(status_code=404, detail="No slides found")

    # Cache the result
    task_result = TaskResult(
        task_id=task_id,
        title=title,
        slides=slides,
        total_sections=len(set(s.section_index for s in slides))
    )
    task_results[task_id] = task_result

    return task_result


@router.delete("/slide/{task_id}/{section_index}")
async def delete_slide(
    task_id: str,
    section_index: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Delete a slide and refund the balance."""
    settings = get_settings()
    output_dir = settings.output_dir / task_id

    if not output_dir.exists():
        raise HTTPException(status_code=404, detail="Task not found")

    # Find and delete all files for this section (all aspect ratios)
    deleted_count = 0
    for file in output_dir.glob(f"slide_{section_index:02d}_*.png"):
        file.unlink()
        deleted_count += 1

    if deleted_count == 0:
        raise HTTPException(status_code=404, detail="Slide not found")

    # Refund balance (1 per page, regardless of aspect ratios)
    user.balance += 1
    await db.commit()

    # Update cached results
    if task_id in task_results:
        task_results[task_id].slides = [
            s for s in task_results[task_id].slides
            if s.section_index != section_index
        ]
        task_results[task_id].total_sections -= 1

    # Update generation record
    result = await db.execute(
        select(Generation).where(Generation.task_id == task_id)
    )
    generation = result.scalar_one_or_none()
    if generation:
        generation.slide_count = max(0, generation.slide_count - 1)
        await db.commit()

    return {
        "message": "Slide deleted",
        "refunded": 1,
        "new_balance": user.balance
    }


@router.get("/prompts/{style}")
async def get_prompt_template(style: str):
    """获取指定风格的 prompt 模板"""
    try:
        title_template, content_template = load_prompt(style)
        return {
            "style": style,
            "title_template": title_template,
            "content_template": content_template
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/prompts")
async def list_prompt_styles():
    """获取所有可用的风格列表"""
    return {"styles": get_available_styles()}
