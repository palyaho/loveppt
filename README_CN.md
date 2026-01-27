# LovePPT

**AI 驱动的文章转 PPT 工具**

LovePPT 使用 AI 技术将文章和文本内容转换为专业的演示文稿。它利用 GPT-4o 进行智能内容提取和分段，使用 Gemini 生成多种企业设计风格的精美幻灯片图片。

![LovePPT](static/LovePPT.png)

## 功能特性

- **多种输入方式**
  - 直接文本输入
  - URL 文章提取
  - 深度研究模式（AI 驱动的研究）
  - 高级用户的手动 JSON 模式

- **智能内容处理**
  - AI 驱动的文章智能分段
  - 结构化内容提取与分析
  - 支持报告类和对话类内容
  - 基于 Token 的大文章分块处理

- **专业设计风格**
  - Apple Keynote 风格
  - McKinsey 咨询风格
  - Professional 企业风格
  - 甲子（中国企业）风格

- **灵活输出**
  - 16:9（横向）和 9:16（纵向）两种比例
  - 4K 分辨率输出
  - 实时生成进度追踪
  - PDF 导出
  - 单张和批量图片下载

- **用户管理**
  - 邮箱/密码认证
  - 生成历史记录
  - 管理员面板

## 技术栈

**后端：**
- FastAPI (Python 3.11+)
- SQLAlchemy 异步支持 (SQLite)
- JWT 认证

**AI/LLM：**
- OpenAI GPT-4o（内容提取）
- Google Gemini（图片生成）
- Neko API（可选备用图片生成）

**前端：**
- Jinja2 模板
- TailwindCSS 毛玻璃设计
- Alpine.js 交互

## 快速开始

### 环境要求

- Python 3.11+
- OpenAI API 密钥
- Google API 密钥（用于 Gemini）

### 安装步骤

1. **克隆仓库**
   ```bash
   git clone https://github.com/yourusername/loveppt.git
   cd loveppt
   ```

2. **设置 Python 环境**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **配置环境变量**
   ```bash
   cp .env.example .env
   ```

   编辑 `.env` 文件，添加你的 API 密钥：
   ```env
   OPENAI_API_KEY=sk-your-openai-api-key
   GOOGLE_API_KEY=your-google-api-key
   JWT_SECRET_KEY=your-secret-key-change-in-production
   ```

4. **运行应用**
   ```bash
   python -m app.main
   ```

   应用将在 `http://localhost:8000` 启动

### Docker 部署

```bash
docker build -t loveppt:latest .
docker run -p 8000:8000 --env-file .env loveppt:latest
```

## 配置说明

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `OPENAI_API_KEY` | OpenAI API 密钥（用于 GPT-4o） | 必填 |
| `GOOGLE_API_KEY` | Google API 密钥（用于 Gemini） | 必填 |
| `NEKO_API_KEY` | Neko API 密钥（可选备用） | 可选 |
| `IMAGE_API_PRIORITY` | 图片 API 优先级："auto"、"neko"、"google" | auto |
| `OUTPUT_DIR` | 生成图片的目录 | ./output |
| `MAX_SECTIONS` | 每篇文章最大段落数 | 20 |
| `DEFAULT_RESOLUTION` | 图片分辨率：1K、2K、4K | 4K |
| `JWT_SECRET_KEY` | JWT 令牌密钥 | 必填 |
| `ADMIN_SECRET` | 管理员面板访问密钥 | admin123 |

## 项目结构

```
loveppt/
├── app/
│   ├── main.py              # FastAPI 应用入口
│   ├── config.py            # 配置设置
│   ├── database.py          # 数据库设置
│   ├── auth/                # 认证逻辑
│   ├── models/              # SQLAlchemy 模型
│   ├── routers/             # API 路由处理
│   ├── services/            # 业务逻辑
│   │   ├── section_extractor.py   # 文章分段
│   │   ├── content_extractor.py   # 内容提取
│   │   └── image_generator.py     # 幻灯片图片生成
│   ├── prompts/             # LLM 提示词模板
│   └── templates/           # Jinja2 HTML 模板
├── static/                  # 静态资源
├── output/                  # 生成的幻灯片
├── requirements.txt         # Python 依赖
├── Dockerfile              # 容器配置
└── .env.example            # 环境变量模板
```

## API 接口

### 认证
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户

### 用户
- `GET /api/user/balance` - 获取用户余额
- `GET /api/user/history` - 获取生成历史

### 文章处理
- `POST /api/article/segment` - 文章分段
- `POST /api/article/extract` - 内容提取

### 生成
- `POST /api/generate` - 开始 PPT 生成
- `GET /api/generate/{task_id}/progress` - 获取生成进度
- `GET /api/generate/{task_id}/result` - 获取最终结果

### 管理
- `GET /api/admin/users` - 查看所有用户
- `GET /api/admin/generations` - 查看所有生成记录
- `POST /api/admin/add-balance` - 增加用户余额
- `GET /api/admin/api-settings` - 获取 API 设置
- `POST /api/admin/api-settings` - 更新 API 设置

## 使用流程

1. **注册/登录** - 创建账号或登录
2. **输入内容** - 粘贴文章文本或 URL
3. **查看分段** - AI 将内容分割成幻灯片段落
4. **编辑（可选）** - 修改段落标题、要点和数据
5. **选择风格** - 从 Apple、McKinsey、Professional、甲子中选择
6. **生成** - AI 创建精美的幻灯片图片
7. **下载** - 获取单张图片、批量下载或 PDF

## 开发

### 开发模式运行

```bash
# 安装依赖
pip install -r requirements.txt

# 自动重载运行
uvicorn app.main:app --reload --port 8000
```

### 运行测试

```bash
pytest
```

## 部署

### Cloud Run

项目包含 Google Cloud Run 部署配置：

```bash
gcloud run deploy loveppt \
  --source . \
  --region us-central1 \
  --allow-unauthenticated
```

### 阿里云 ECS

请参阅 `deploy/README.md` 获取阿里云 ECS 部署说明。

## 许可证

MIT 许可证 - 详见 [LICENSE](LICENSE)

## 贡献

欢迎贡献代码！请随时提交 Pull Request。

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 致谢

- OpenAI 提供 GPT-4o
- Google 提供 Gemini AI
- FastAPI 团队
- 所有贡献者

---

Made with love by LovePPT 团队
