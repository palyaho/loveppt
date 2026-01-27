from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from contextlib import asynccontextmanager
from pathlib import Path

from app.routers import article, generate, deep_research, auth, user, admin
from app.config import get_settings
from app.database import init_db
from app.auth.jwt import verify_token


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化数据库
    await init_db()
    yield
    # 关闭时清理（如需要）


app = FastAPI(
    title="LovePPT",
    description="Convert articles to Apple-style presentation slides",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files and output directory
app.mount("/static", StaticFiles(directory="static"), name="static")

# Create output directory if it doesn't exist
settings = get_settings()
settings.output_dir.mkdir(parents=True, exist_ok=True)
app.mount("/output", StaticFiles(directory=str(settings.output_dir)), name="output")

# Templates
templates = Jinja2Templates(directory="app/templates")

# Include routers
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(article.router)
app.include_router(generate.router)
app.include_router(deep_research.router)
app.include_router(admin.router)


@app.get("/", response_class=HTMLResponse)
async def landing(request: Request):
    """Landing page."""
    return templates.TemplateResponse("landing.html", {"request": request})


@app.get("/app")
async def app_page(request: Request):
    """Main app page. Requires authentication."""
    token = request.cookies.get("access_token")
    if not token or not verify_token(token):
        return RedirectResponse(url="/login?next=/app", status_code=302)
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/templates", response_class=HTMLResponse)
async def templates_page(request: Request):
    """Templates gallery page."""
    return templates.TemplateResponse("templates.html", {"request": request})


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Login page."""
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Register page."""
    return templates.TemplateResponse("register.html", {"request": request})


@app.get("/account")
async def account_page(request: Request):
    """User account page. Requires authentication."""
    token = request.cookies.get("access_token")
    if not token or not verify_token(token):
        return RedirectResponse(url="/login?next=/account", status_code=302)
    return templates.TemplateResponse("account.html", {"request": request})


@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    """Admin panel page."""
    return templates.TemplateResponse("admin.html", {"request": request})


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
