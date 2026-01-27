"""管理后台路由"""
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta, timezone

from app.database import get_db
from app.models.user import User, Generation
from app.config import get_settings
from pathlib import Path
import json
import re

router = APIRouter(tags=["admin"])
settings = get_settings()
templates = Jinja2Templates(directory="app/templates")

# 运行时设置（覆盖 config）
_runtime_settings = {
    "image_api_priority": None  # None 表示使用 config 中的默认值
}


def verify_admin(secret: str):
    """验证管理员密钥"""
    if secret != settings.admin_secret:
        raise HTTPException(status_code=403, detail="密钥错误")


@router.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    """管理后台页面"""
    return templates.TemplateResponse("admin.html", {"request": request})


@router.get("/api/admin/users")
async def get_all_users(
    secret: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """获取所有用户"""
    verify_admin(secret)

    result = await db.execute(
        select(User).order_by(User.created_at.desc())
    )
    users = result.scalars().all()

    return [
        {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "balance": user.balance,
            "total_purchased": user.total_purchased,
            "total_used": user.total_used,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        }
        for user in users
    ]


def get_image_api_priority() -> str:
    """获取当前图片 API 优先级设置"""
    if _runtime_settings["image_api_priority"] is not None:
        return _runtime_settings["image_api_priority"]
    return settings.image_api_priority


def get_current_api_info() -> dict:
    """获取当前使用的 API 信息"""
    priority = get_image_api_priority()
    utc_hour = datetime.now(timezone.utc).hour

    if priority == "neko":
        primary, fallback = "neko", "google"
    elif priority == "google":
        primary, fallback = "google", "neko"
    else:  # auto
        is_na_daytime = utc_hour >= 14 or utc_hour < 6
        if is_na_daytime:
            primary, fallback = "neko", "google"
        else:
            primary, fallback = "google", "neko"

    return {
        "priority_setting": priority,
        "current_primary": primary,
        "current_fallback": fallback,
        "utc_hour": utc_hour,
        "is_na_daytime": utc_hour >= 14 or utc_hour < 6
    }


class ApiPriorityRequest(BaseModel):
    priority: str  # "auto", "neko", "google"


class AddBalanceRequest(BaseModel):
    user_id: str
    amount: int  # 要增加的张数


@router.get("/api/admin/api-settings")
async def get_api_settings(secret: str = Query(...)):
    """获取 API 设置"""
    verify_admin(secret)
    return get_current_api_info()


@router.post("/api/admin/api-settings")
async def set_api_settings(
    req: ApiPriorityRequest,
    secret: str = Query(...)
):
    """设置 API 优先级"""
    verify_admin(secret)

    if req.priority not in ["auto", "neko", "google"]:
        raise HTTPException(status_code=400, detail="无效的优先级设置，可选值：auto, neko, google")

    _runtime_settings["image_api_priority"] = req.priority
    return {"message": "设置已更新", **get_current_api_info()}


@router.post("/api/admin/add-balance")
async def add_user_balance(
    req: AddBalanceRequest,
    secret: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """给用户增加额度"""
    verify_admin(secret)

    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="额度必须大于0")

    result = await db.execute(select(User).where(User.id == req.user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    old_balance = user.balance
    user.balance += req.amount
    await db.commit()

    return {
        "message": f"成功为用户增加 {req.amount} 张额度",
        "user_email": user.email,
        "old_balance": old_balance,
        "new_balance": user.balance
    }


@router.get("/api/admin/generations")
async def get_all_generations(
    secret: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """获取所有生成记录"""
    verify_admin(secret)

    result = await db.execute(
        select(Generation, User)
        .join(User, Generation.user_id == User.id)
        .order_by(Generation.created_at.desc())
        .limit(100)
    )
    rows = result.all()

    return [
        {
            "id": gen.id,
            "task_id": gen.task_id,
            "user_id": gen.user_id,
            "user_email": user.email,
            "title": gen.title,
            "style": gen.style,
            "slide_count": gen.slide_count,
            "created_at": gen.created_at.isoformat() if gen.created_at else None,
            "thumbnail_url": f"/output/{gen.task_id}/slide_00_16x9.png" if gen.task_id else None,
        }
        for gen, user in rows
    ]


@router.get("/api/admin/generations/{task_id}")
async def get_generation_detail(
    task_id: str,
    secret: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """获取单个生成记录详情"""
    verify_admin(secret)

    result = await db.execute(
        select(Generation, User)
        .join(User, Generation.user_id == User.id)
        .where(Generation.task_id == task_id)
    )
    row = result.first()

    if not row:
        raise HTTPException(status_code=404, detail="记录不存在")

    gen, user = row

    # 解析 sections JSON
    sections = []
    if gen.sections_json:
        try:
            sections = json.loads(gen.sections_json)
        except json.JSONDecodeError:
            pass

    # 获取所有图片
    output_dir = settings.output_dir / task_id
    slides = []
    if output_dir.exists():
        for file in sorted(output_dir.glob("slide_*.png")):
            match = re.match(r'slide_(\d+)_(\d+)x(\d+)\.png', file.name)
            if match:
                section_index = int(match.group(1))
                ar_w, ar_h = match.group(2), match.group(3)
                aspect_ratio = f"{ar_w}:{ar_h}" if ar_w == "16" else f"{ar_h}:{ar_w}"
                slides.append({
                    "section_index": section_index,
                    "aspect_ratio": aspect_ratio,
                    "image_url": f"/output/{task_id}/{file.name}"
                })

    return {
        "id": gen.id,
        "task_id": gen.task_id,
        "user_id": gen.user_id,
        "user_email": user.email,
        "title": gen.title,
        "style": gen.style,
        "slide_count": gen.slide_count,
        "created_at": gen.created_at.isoformat() if gen.created_at else None,
        "sections": sections,
        "slides": slides,
    }
