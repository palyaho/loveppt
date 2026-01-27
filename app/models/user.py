"""用户相关数据模型"""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Numeric, Text
from sqlalchemy.dialects.sqlite import JSON
from datetime import datetime
import uuid

from app.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(100))
    balance = Column(Integer, default=100)  # 剩余张数 (开源版本默认100张)
    total_purchased = Column(Integer, default=0)  # 累计获得
    total_used = Column(Integer, default=0)  # 累计使用
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login_at = Column(DateTime)


class Order(Base):
    """订单表"""
    __tablename__ = "orders"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Numeric(10, 2), nullable=False)  # 金额
    slides = Column(Integer, nullable=False)  # 购买张数
    status = Column(String(20), default="pending")  # pending, paid, failed
    payment_method = Column(String(20))  # wechat, alipay
    payment_id = Column(String(255))  # 第三方支付单号
    created_at = Column(DateTime, default=datetime.utcnow)
    paid_at = Column(DateTime)


class Generation(Base):
    """生成记录表"""
    __tablename__ = "generations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    task_id = Column(String(100))
    title = Column(String(500))
    style = Column(String(50))
    slide_count = Column(Integer)  # 消耗张数
    sections_json = Column(Text)  # JSON 格式存储 sections 数据
    created_at = Column(DateTime, default=datetime.utcnow)
