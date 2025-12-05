@echo off
REM Setup script for Interview Prep RAG Bot (Windows)

echo Setting up Interview Prep RAG Bot...

REM Backend setup
echo Setting up backend...
cd backend
python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt
python -m app.core.init_db
cd ..

REM Frontend setup
echo Setting up frontend...
cd frontend
call npm install
cd ..

echo Setup complete!
echo.
echo To run the backend:
echo   cd backend
echo   venv\Scripts\activate
echo   uvicorn app.main:app --reload
echo.
echo To run the frontend:
echo   cd frontend
echo   npm run dev
echo.
echo Don't forget to:
echo   1. Create backend\.env with your OPENAI_API_KEY
echo   2. Create frontend\.env.local with NEXT_PUBLIC_BACKEND_API_URL=http://localhost:8000

