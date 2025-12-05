# Backend - Interview Prep RAG Bot

FastAPI backend for the Interview Prep RAG Bot application.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```bash
cp .env.example .env
```

3. Set your OpenAI API key in `.env`:
```
OPENAI_API_KEY=your-key-here
```

4. Initialize database:
```bash
python -m app.core.init_db
```

5. Run the server:
```bash
uvicorn app.main:app --reload
```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Project Structure

- `app/main.py` - FastAPI application entry point
- `app/api/` - API route handlers
- `app/core/` - Configuration, security, database setup
- `app/models/` - SQLAlchemy database models
- `app/services/` - Business logic (RAG, embeddings, vector store)

## Environment Variables

See `.env.example` for all available configuration options.

