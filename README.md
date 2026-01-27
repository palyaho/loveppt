# LovePPT

**AI-Powered Article to Presentation Converter**

LovePPT transforms articles and text content into professional, publication-quality PowerPoint presentations using AI. It leverages GPT-4o for intelligent content extraction and segmentation, and Gemini for generating stunning slide images in various corporate design styles.

![LovePPT](static/LovePPT.png)

## Features

- **Multiple Input Sources**
  - Direct text input
  - URL article extraction
  - Deep research mode (AI-powered research)
  - Manual JSON mode for advanced users

- **Intelligent Content Processing**
  - AI-powered article segmentation into logical sections
  - Smart content extraction with structural analysis
  - Support for report-type and dialogue-type content
  - Token-based chunking for large articles

- **Professional Design Styles**
  - Apple Keynote style
  - McKinsey consulting style
  - Professional corporate style
  - Jiazi (Chinese corporate) style

- **Flexible Output**
  - 16:9 (landscape) and 9:16 (portrait) aspect ratios
  - 4K resolution output
  - Real-time generation progress tracking
  - PDF export with proper ordering
  - Individual and bulk image downloads

- **User Management**
  - Email/password authentication
  - Generation history with metadata
  - Admin panel for user management

## Tech Stack

**Backend:**
- FastAPI (Python 3.11+)
- SQLAlchemy with async support (SQLite)
- JWT authentication

**AI/LLM:**
- OpenAI GPT-4o (content extraction)
- Google Gemini (image generation)
- Neko API (optional backup image generation)

**Frontend:**
- Jinja2 templates
- TailwindCSS with glassmorphism design
- Alpine.js for interactivity

## Quick Start

### Prerequisites

- Python 3.11+
- OpenAI API key
- Google API key (for Gemini)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/loveppt.git
   cd loveppt
   ```

2. **Set up Python environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your API keys:
   ```env
   OPENAI_API_KEY=sk-your-openai-api-key
   GOOGLE_API_KEY=your-google-api-key
   JWT_SECRET_KEY=your-secret-key-change-in-production
   ```

4. **Run the application**
   ```bash
   python -m app.main
   ```

   The application will be available at `http://localhost:8000`

### Docker Deployment

```bash
docker build -t loveppt:latest .
docker run -p 8000:8000 --env-file .env loveppt:latest
```

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4o | Required |
| `GOOGLE_API_KEY` | Google API key for Gemini | Required |
| `NEKO_API_KEY` | Neko API key (optional backup) | Optional |
| `IMAGE_API_PRIORITY` | Image API priority: "auto", "neko", "google" | auto |
| `OUTPUT_DIR` | Directory for generated images | ./output |
| `MAX_SECTIONS` | Maximum sections per article | 20 |
| `DEFAULT_RESOLUTION` | Image resolution: 1K, 2K, 4K | 4K |
| `JWT_SECRET_KEY` | Secret key for JWT tokens | Required |
| `ADMIN_SECRET` | Admin panel access key | admin123 |

## Project Structure

```
loveppt/
├── app/
│   ├── main.py              # FastAPI application entry
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database setup
│   ├── auth/                # Authentication logic
│   ├── models/              # SQLAlchemy models
│   ├── routers/             # API route handlers
│   ├── services/            # Business logic
│   │   ├── section_extractor.py   # Article segmentation
│   │   ├── content_extractor.py   # Content extraction
│   │   └── image_generator.py     # Slide image generation
│   ├── prompts/             # LLM prompt templates
│   └── templates/           # Jinja2 HTML templates
├── static/                  # Static assets
├── output/                  # Generated slides
├── requirements.txt         # Python dependencies
├── Dockerfile              # Container configuration
└── .env.example            # Environment template
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user

### User
- `GET /api/user/balance` - Get user balance
- `GET /api/user/history` - Get generation history

### Article Processing
- `POST /api/article/segment` - Segment article into sections
- `POST /api/article/extract` - Extract section content

### Generation
- `POST /api/generate` - Start PPT generation
- `GET /api/generate/{task_id}/progress` - Get generation progress
- `GET /api/generate/{task_id}/result` - Get final result

### Admin
- `GET /api/admin/users` - View all users
- `GET /api/admin/generations` - View all generations
- `POST /api/admin/add-balance` - Add user balance
- `GET /api/admin/api-settings` - Get API settings
- `POST /api/admin/api-settings` - Update API settings

## Usage

1. **Register/Login** - Create an account or log in
2. **Input Content** - Paste article text or URL
3. **Review Sections** - AI segments your content into slide sections
4. **Edit (Optional)** - Modify section titles, key points, and data
5. **Choose Style** - Select from Apple, McKinsey, Professional, or Jiazi
6. **Generate** - AI creates beautiful slide images
7. **Download** - Get individual images, bulk download, or PDF

## Development

### Running in Development Mode

```bash
# Install dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn app.main:app --reload --port 8000
```

### Running Tests

```bash
pytest
```

## Deployment

### Cloud Run

The project includes configuration for Google Cloud Run deployment:

```bash
gcloud run deploy loveppt \
  --source . \
  --region us-central1 \
  --allow-unauthenticated
```

### Aliyun ECS

See `deploy/README.md` for Aliyun ECS deployment instructions.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Acknowledgments

- OpenAI for GPT-4o
- Google for Gemini AI
- The FastAPI team
- All contributors

---

Made with love by the LovePPT team
