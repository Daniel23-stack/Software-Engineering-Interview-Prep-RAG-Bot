from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.services.rag_service import RAGService

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


class SourceInfo(BaseModel):
    filename: str
    document_id: int | None


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceInfo]
    chunks_used: int


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Chat endpoint with RAG."""
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    rag_service = RAGService()
    
    try:
        result = rag_service.generate_response(
            query=request.message,
            user_id=current_user.id
        )
        
        # Convert sources to response format
        sources = [
            SourceInfo(
                filename=src.get("filename", "Unknown"),
                document_id=src.get("document_id")
            )
            for src in result["sources"]
        ]
        
        return ChatResponse(
            answer=result["answer"],
            sources=sources,
            chunks_used=result["chunks_used"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating response: {str(e)}"
        )

