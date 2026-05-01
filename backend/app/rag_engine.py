import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import uuid
from io import BytesIO
from PyPDF2 import PdfReader

class RAGEngine:
    def __init__(self, embedding_model: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(embedding_model)
        self.dimension = 384  # all-MiniLM-L6-v2 dimension
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = {}  # doc_id -> {filename, text, chunks}
        self.chunk_metadata = []  # List of {doc_id, source, text, chunk_id}
        
    def extract_pdf_text(self, content: bytes) -> str:
        """Extract text from PDF bytes"""
        try:
            pdf_file = BytesIO(content)
            reader = PdfReader(pdf_file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Failed to extract PDF text: {str(e)}")
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def index_document(self, filename: str, text: str) -> str:
        """Index a document for RAG retrieval"""
        doc_id = str(uuid.uuid4())
        
        # Chunk the document
        chunks = self.chunk_text(text)
        
        # Generate embeddings
        embeddings = self.model.encode(chunks)
        
        # Add to FAISS index
        self.index.add(np.array(embeddings).astype('float32'))
        
        # Store metadata
        for i, chunk in enumerate(chunks):
            self.chunk_metadata.append({
                "doc_id": doc_id,
                "source": filename,
                "text": chunk,
                "chunk_id": len(self.chunk_metadata)
            })
        
        # Store document
        self.documents[doc_id] = {
            "filename": filename,
            "text": text,
            "chunks": chunks
        }
        
        return doc_id
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """Retrieve relevant chunks for a query"""
        if self.index.ntotal == 0:
            return []
        
        # Encode query
        query_embedding = self.model.encode([query])
        
        # Search FAISS index
        distances, indices = self.index.search(
            np.array(query_embedding).astype('float32'), 
            min(top_k, self.index.ntotal)
        )
        
        # Retrieve metadata
        results = []
        for idx in indices[0]:
            if idx < len(self.chunk_metadata):
                results.append(self.chunk_metadata[idx])
        
        return results
    
    def get_document_chunks(self, doc_id: str) -> List[str]:
        """Get all chunks for a document"""
        if doc_id in self.documents:
            return self.documents[doc_id]["chunks"]
        return []
    
    def remove_document(self, doc_id: str):
        """Remove a document from the index"""
        if doc_id not in self.documents:
            return
        
        # Remove chunks from metadata
        self.chunk_metadata = [
            chunk for chunk in self.chunk_metadata 
            if chunk["doc_id"] != doc_id
        ]
        
        # Rebuild FAISS index
        self.index = faiss.IndexFlatL2(self.dimension)
        if self.chunk_metadata:
            chunks = [chunk["text"] for chunk in self.chunk_metadata]
            embeddings = self.model.encode(chunks)
            self.index.add(np.array(embeddings).astype('float32'))
        
        # Remove document
        del self.documents[doc_id]
    
    def get_average_context_size(self) -> int:
        """Get average context size in tokens"""
        if not self.chunk_metadata:
            return 0
        
        total_chars = sum(len(chunk["text"]) for chunk in self.chunk_metadata[:3])
        return total_chars // 4  # Rough token estimation
    
    def is_ready(self) -> bool:
        """Check if RAG engine is ready"""
        return self.model is not None
