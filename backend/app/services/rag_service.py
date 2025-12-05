from typing import List, Dict
from openai import OpenAI
from app.core.config import settings
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore


class RAGService:
    """RAG (Retrieval-Augmented Generation) service."""
    
    def __init__(self):
        """Initialize RAG service components."""
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.chat_model = settings.CHAT_MODEL
    
    def generate_response(
        self,
        query: str,
        user_id: int,
        top_k: int = None
    ) -> Dict[str, any]:
        """Generate a response using RAG."""
        # Generate query embedding
        query_embedding = self.embedding_service.generate_embedding(query)
        
        # Retrieve relevant chunks
        relevant_chunks = self.vector_store.query(
            query_embedding=query_embedding,
            user_id=user_id,
            top_k=top_k
        )
        
        # Build context from retrieved chunks
        context = self._build_context(relevant_chunks)
        
        # Construct prompt with context
        prompt = self._construct_prompt(query, context)
        
        # Generate response using OpenAI
        response = self.client.chat.completions.create(
            model=self.chat_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an AI assistant helping software engineers prepare for interviews. Use the provided context from their study materials to answer questions accurately. Cite specific sources when referencing the materials."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        answer = response.choices[0].message.content
        
        # Extract source references
        sources = self._extract_sources(relevant_chunks)
        
        return {
            "answer": answer,
            "sources": sources,
            "chunks_used": len(relevant_chunks)
        }
    
    def _build_context(self, chunks: List[Dict]) -> str:
        """Build context string from retrieved chunks."""
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            metadata = chunk.get("metadata", {})
            filename = metadata.get("filename", "Unknown")
            chunk_index = metadata.get("chunk_index", i)
            context_parts.append(
                f"[Source {i}: {filename}, Chunk {chunk_index}]\n{chunk['text']}\n"
            )
        return "\n".join(context_parts)
    
    def _construct_prompt(self, query: str, context: str) -> str:
        """Construct the prompt with query and context."""
        return f"""Based on the following context from your study materials, please answer the question. If the answer is not in the context, say so.

Context:
{context}

Question: {query}

Please provide a comprehensive answer with examples if applicable. Reference the specific sources when using information from them."""
    
    def _extract_sources(self, chunks: List[Dict]) -> List[Dict]:
        """Extract source information from chunks."""
        sources = []
        seen_files = set()
        
        for chunk in chunks:
            metadata = chunk.get("metadata", {})
            filename = metadata.get("filename", "Unknown")
            document_id = metadata.get("document_id")
            
            if filename not in seen_files:
                sources.append({
                    "filename": filename,
                    "document_id": document_id
                })
                seen_files.add(filename)
        
        return sources

