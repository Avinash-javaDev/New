# Vectorstore module - Simple in-memory implementation
import os
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional

load_dotenv()

# In-memory storage for vectors
class SimpleVectorStore:
    def __init__(self):
        self.vectors = {}
    
    def upsert(self, vectors: List[Dict[str, Any]]):
        """Store vectors in memory"""
        for vector in vectors:
            vector_id = vector.get("id", "")
            self.vectors[vector_id] = vector
    
    def query(self, vector: List[float], top_k: int = 5, include_metadata: bool = True, filter: Optional[Dict] = None):
        """Query vectors using keyword matching (no embeddings)"""
        results = []
        
        # Get all vectors 
        for vec_id, vec_data in self.vectors.items():
            if filter and vec_data.get("metadata", {}).get("org_id") != filter.get("org_id"):
                continue
            
            # Always return all vectors since we can't do real similarity
            # The API will use the text content directly
            result = {
                "id": vec_id,
                "score": 1.0,  # Default score
                "text": vec_data.get("text", "")
            }
            if include_metadata:
                result["metadata"] = vec_data.get("metadata", {})
            
            results.append(result)
        
        # Return all available results
        return {"matches": results[:top_k] if results else []}
    
    def upsert_text(self, texts: List[Dict[str, str]]):
        """Store text documents"""
        for i, text_obj in enumerate(texts):
            self.vectors[f"text_{i}"] = {
                "id": f"text_{i}",
                "text": text_obj.get("text", ""),
                "metadata": text_obj.get("metadata", {}),
                "vector": text_obj.get("vector", [])
            }

# Global vectorstore instance
_vectorstore = SimpleVectorStore()

def get_index():
    """Get or create the vectorstore instance"""
    return _vectorstore

def add_document(text: str, metadata: Dict[str, Any] = None):
    """Add a document to the vectorstore"""
    vector_id = f"doc_{len(_vectorstore.vectors)}"
    _vectorstore.upsert([{
        "id": vector_id,
        "text": text,
        "metadata": metadata or {},
        "vector": [0.0] * 768  # Placeholder vector
    }])