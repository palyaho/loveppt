from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path
from typing import Optional


class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_base_url: Optional[str] = None
    google_api_key: str = ""
    # Neko API (备用图片生成)
    neko_api_key: str = ""
    neko_base_url: str = "https://nekoapi.com"

    # 图片生成 API 优先级: "auto"(根据时间自动), "neko", "google"
    image_api_priority: str = "auto"
    output_dir: Path = Path("./output")
    max_sections: int = 20
    default_resolution: str = "4K"

    # JWT 配置
    jwt_secret_key: str = "your-secret-key-change-in-production"

    # 产品配置
    free_slides: int = 100  # 注册赠送张数（开源版本默认给予足够额度）

    # Admin 配置
    admin_secret: str = "admin123"  # 管理员密钥
    site_url: str = "http://localhost:8000"  # 网站地址

    # SMTP 邮件配置
    smtp_host: str = ""
    smtp_port: int = 465
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = ""
    smtp_use_tls: bool = True
    smtp_start_tls: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
