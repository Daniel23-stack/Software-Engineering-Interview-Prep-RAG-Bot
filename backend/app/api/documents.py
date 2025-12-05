from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from typing import List
from pathlib import Path
import os
import shutil
from datetime import datetime
from app.core.database import get_db
from app.core.config import settings
from app.api.auth import get_current_user
from app.models.user import User
from app.models.document import Document
from app.services.document_processor import DocumentProcessor
from app.services.vector_store import VectorStore
from app.services.embedding_service import EmbeddingService
from pydantic import BaseModel

router = APIRouter()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


class DocumentResponse(BaseModel):
    id: int
    filename: str
    uploaded_at: datetime
    processed_at: datetime | None
    chunk_count: int

    class Config:
        from_attributes = True


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload and process a document."""
    # Validate file type
    allowed_extensions = {'.pdf', '.txt', '.md', '.markdown', '.docx'}
    file_ext = Path(file.filename).suffix.lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not supported. Allowed types: {', '.join(allowed_extensions)}"
        )
    
    # Save file
    file_path = os.path.join(settings.UPLOAD_DIR, f"{current_user.id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # Create document record first (before processing)
        document = Document(
            user_id=current_user.id,
            filename=file.filename,
            file_path=file_path,
            chunk_count=0
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Extract text from document
        processor = DocumentProcessor()
        text = processor.process_file(file_path)
        
        # Chunk the text
        chunks = processor.chunk_text(text)
        
        # Generate embeddings and store in vector DB
        embedding_service = EmbeddingService()
        vector_store = VectorStore()
        
        embeddings = embedding_service.generate_embeddings(chunks)
        
        # Store chunks in vector DB with metadata (now we have document_id)
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            vector_store.add_document(
                text=chunk,
                embedding=embedding,
                metadata={
                    "user_id": current_user.id,
                    "document_id": document.id,
                    "chunk_index": i,
                    "filename": file.filename
                }
            )
        
        # Update document with processed status
        document.processed_at = datetime.utcnow()
        document.chunk_count = len(chunks)
        db.commit()
        db.refresh(document)
        
        return document
    
    except Exception as e:
        # Clean up file on error
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}"
        )


@router.get("", response_model=List[DocumentResponse])
async def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all documents for the current user."""
    documents = db.query(Document).filter(Document.user_id == current_user.id).all()
    return documents


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a document and its chunks from vector DB."""
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Delete from vector DB
    vector_store = VectorStore()
    vector_store.delete_document(document_id=document.id, user_id=current_user.id)
    
    # Delete file
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    # Delete from database
    db.delete(document)
    db.commit()
    
    return None

