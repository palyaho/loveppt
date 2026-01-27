"""用户相关路由"""
from typing import Optional, List
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.database import get_db
from app.models.user import User, Generation
from app.auth import get_current_user

router = APIRouter(prefix="/api/user", tags=["user"])


class BalanceResponse(BaseModel):
    balance: int
    total_purchased: int
    total_used: int


class GenerationRecord(BaseModel):
    id: str
    task_id: Optional[str]
    title: Optional[str]
    style: Optional[str]
    slide_count: Optional[int]
    created_at: datetime
    thumbnail_url: Optional[str] = None


class HistoryResponse(BaseModel):
    records: List[GenerationRecord]
    total: int


@router.get("/balance", response_model=BalanceResponse)
async def get_balance(user: User = Depends(get_current_user)):
    """获取用户余额"""
    return BalanceResponse(
        balance=user.balance,
        total_purchased=user.total_purchased,
        total_used=user.total_used,
    )


@router.get("/history", response_model=HistoryResponse)
async def get_history(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
    offset: int = 0
):
    """获取生成历史"""
    # 查询记录
    result = await db.execute(
        select(Generation)
        .where(Generation.user_id == user.id)
        .order_by(Generation.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    records = result.scalars().all()

    # 查询总数
    count_result = await db.execute(
        select(Generation).where(Generation.user_id == user.id)
    )
    total = len(count_result.scalars().all())

    return HistoryResponse(
        records=[
            GenerationRecord(
                id=r.id,
                task_id=r.task_id,
                title=r.title,
                style=r.style,
                slide_count=r.slide_count,
                created_at=r.created_at,
                thumbnail_url=f"/output/{r.task_id}/slide_00_16x9.png" if r.task_id else None,
            )
            for r in records
        ],
        total=total
    )
