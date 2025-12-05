# Software Engineering Interview Prep RAG Bot

A RAG-based chatbot that helps software engineers prepare for interviews by uploading their own preparation materials. The bot retrieves relevant context from your documents and answers interview-style questions with reasoning, examples, and references.

## Features

- 📚 Upload and process various document formats (PDF, TXT, MD, DOCX)
- 🔍 Semantic search across your study materials using embeddings
- 💬 Chat interface with AI-powered responses based on your documents
- 🔐 User authentication and document management
- 📝 Source citations showing which documents were used
- 🎨 Modern, responsive UI built with Next.js and Tailwind CSS

## Tech Stack

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **React Markdown** - Markdown rendering
- **Axios** - HTTP client

### Backend
- **FastAPI** - Python web framework
- **SQLAlchemy** - ORM for database operations
- **ChromaDB** - Vector database for embeddings
- **OpenAI API** - Embeddings and chat completions
- **JWT** - Authentication

## Project Structure

```
software/
├── frontend/                 # Next.js frontend
│   ├── src/
│   │   ├── app/             # Next.js app router pages
│   │   ├── components/      # React components
│   │   ├── lib/             # Utilities and API clients
│   │   └── types/           # TypeScript types
│   └── package.json
├── backend/                  # FastAPI backend
│   ├── app/
│   │   ├── api/             # API routes
│   │   ├── core/            # Configuration and security
│   │   ├── models/          # Database models
│   │   ├── services/        # Business logic (RAG, embeddings)
│   │   └── main.py          # FastAPI app entry
│   └── requirements.txt
├── data/                     # Local storage for uploaded files
├── vector_db/                # ChromaDB database storage
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API key

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the backend directory:
```bash
cp .env.example .env
```

5. Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your-openai-api-key-here
SECRET_KEY=your-secret-key-change-in-production
```

6. Initialize the database:
```bash
python -m app.core.init_db
```

7. Run the backend server:
```bash
uvicorn app.main:app --reload
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create a `.env.local` file:
```bash
cp .env.example .env.local
```

4. Edit `.env.local` and set the backend URL:
```
NEXT_PUBLIC_BACKEND_API_URL=http://localhost:8000
```

5. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

1. **Register/Login**: Create an account or sign in
2. **Upload Documents**: Drag and drop or click to upload your study materials (PDF, TXT, MD, DOCX)
3. **Ask Questions**: Use the chat interface to ask questions about your uploaded materials
4. **View Sources**: Each response includes citations showing which documents were used

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get access token

### Documents
- `POST /api/documents/upload` - Upload and process a document
- `GET /api/documents` - List user's documents
- `DELETE /api/documents/{id}` - Delete a document

### Chat
- `POST /api/chat` - Send a message and get RAG response

### Health
- `GET /api/health` - Health check endpoint

## Configuration

### Backend Configuration

Edit `backend/app/core/config.py` or set environment variables:

- `OPENAI_API_KEY` - Your OpenAI API key (required)
- `SECRET_KEY` - Secret key for JWT tokens
- `DATABASE_URL` - Database connection string
- `CHROMA_DB_PATH` - Path to ChromaDB storage
- `EMBEDDING_MODEL` - OpenAI embedding model (default: `text-embedding-3-small`)
- `CHAT_MODEL` - OpenAI chat model (default: `gpt-4-turbo-preview`)
- `TOP_K_CHUNKS` - Number of chunks to retrieve (default: 5)
- `CHUNK_SIZE` - Size of text chunks (default: 1000)
- `CHUNK_OVERLAP` - Overlap between chunks (default: 200)

### Frontend Configuration

Edit `frontend/.env.local`:

- `NEXT_PUBLIC_BACKEND_API_URL` - Backend API URL

## How It Works

1. **Document Upload**: When you upload a document, it's processed to extract text
2. **Chunking**: The text is split into smaller chunks (1000 tokens with 200 token overlap)
3. **Embedding**: Each chunk is converted to an embedding vector using OpenAI's embedding model
4. **Storage**: Embeddings are stored in ChromaDB with metadata (user_id, document_id, filename)
5. **Query**: When you ask a question:
   - Your question is converted to an embedding
   - Similar chunks are retrieved from ChromaDB using cosine similarity
   - The top-k chunks are used as context
   - OpenAI's chat model generates a response based on the context
   - Sources are cited in the response

## Development

### Running Tests

Backend tests (when implemented):
```bash
cd backend
pytest
```

Frontend tests (when implemented):
```bash
cd frontend
npm test
```

### Building for Production

Backend:
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Frontend:
```bash
cd frontend
npm run build
npm start
```

## Docker (Optional)

A `docker-compose.yml` file is provided for containerized deployment. To use it:

```bash
docker-compose up --build
```

## Troubleshooting

### Backend Issues

- **Database errors**: Make sure the database is initialized with `python -m app.core.init_db`
- **OpenAI API errors**: Verify your API key is correct and you have credits
- **ChromaDB errors**: Ensure the `vector_db` directory exists and is writable

### Frontend Issues

- **CORS errors**: Make sure `CORS_ORIGINS` in backend config includes your frontend URL
- **API connection errors**: Verify `NEXT_PUBLIC_BACKEND_API_URL` is correct
- **Authentication errors**: Check that tokens are being stored in localStorage

## Future Enhancements

- [ ] Streaming responses for better UX
- [ ] Support for more file formats (images with OCR)
- [ ] Document search and filtering
- [ ] Conversation history persistence
- [ ] Export chat sessions
- [ ] Performance optimization (caching, batch processing)
- [ ] Multi-language support

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

