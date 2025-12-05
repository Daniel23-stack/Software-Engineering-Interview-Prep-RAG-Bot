import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Optional
from app.core.config import settings
import uuid


class VectorStore:
    """ChromaDB vector store operations."""
    
    def __init__(self):
        """Initialize ChromaDB client and collection."""
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_DB_PATH,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection_name = "interview_prep_documents"
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=self.collection_name)
        except:
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Interview prep documents"}
            )
    
    def add_document(
        self,
        text: str,
        embedding: List[float],
        metadata: Dict
    ):
        """Add a document chunk to the vector store."""
        doc_id = str(uuid.uuid4())
        
        # Ensure metadata values are properly typed for ChromaDB
        processed_metadata = {
            k: (int(v) if isinstance(v, bool) else v) if isinstance(v, (int, str, float, bool)) else str(v)
            for k, v in metadata.items()
        }
        
        self.collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[processed_metadata]
        )
    
    def query(
        self,
        query_embedding: List[float],
        user_id: int,
        top_k: int = None
    ) -> List[Dict]:
        """Query similar documents for a user."""
        if top_k is None:
            top_k = settings.TOP_K_CHUNKS
        
        # ChromaDB where clause filters by metadata
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where={"user_id": user_id} if user_id else None
        )
        
        # Format results
        documents = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                documents.append({
                    "text": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i] if 'distances' in results else None
                })
        
        return documents
    
    def update_document_metadata(
        self,
        user_id: int,
        filename: str,
        document_id: int
    ):
        """Update metadata for chunks belonging to a document."""
        # Get all chunks for this user and filename
        all_results = self.collection.get(
            where={"user_id": user_id, "filename": filename}
        )
        
        # Update metadata for each chunk
        if all_results['ids']:
            for doc_id in all_results['ids']:
                # Get current metadata
                idx = all_results['ids'].index(doc_id)
                current_metadata = all_results['metadatas'][idx]
                current_metadata['document_id'] = document_id
                
                # Update (ChromaDB doesn't have direct update, so we delete and re-add)
                text = all_results['documents'][idx]
                embedding = all_results['embeddings'][idx]
                
                self.collection.delete(ids=[doc_id])
                self.collection.add(
                    ids=[doc_id],
                    embeddings=[embedding],
                    documents=[text],
                    metadatas=[current_metadata]
                )
    
    def delete_document(self, document_id: int, user_id: int):
        """Delete all chunks for a document."""
        # Get all chunks for this document
        all_results = self.collection.get(
            where={"document_id": document_id, "user_id": user_id}
        )
        
        if all_results['ids']:
            self.collection.delete(ids=all_results['ids'])

