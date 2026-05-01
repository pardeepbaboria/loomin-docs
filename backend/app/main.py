from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import time
import uuid
from app.rag_engine import RAGEngine
from app.database import Database
from app.pii_sanitizer import PIISanitizer
from app.ollama_client import OllamaClient

app = FastAPI(title="Loomin-Docs Backend")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
db = Database()
rag_engine = RAGEngine()
pii_sanitizer = PIISanitizer()
ollama_client = OllamaClient()

class ChatRequest(BaseModel):
    message: str
    model: str = "llama3"
    document_context: Optional[str] = None

class EditRequest(BaseModel):
    text: str
    action: str  # "summarize" or "improve"
    model: str = "llama3"

class ChatResponse(BaseModel):
    response: str
    citations: List[dict]
    metadata: dict

@app.on_event("startup")
async def startup_event():
    db.init_db()

@app.get("/")
async def root():
    return {"status": "Loomin-Docs Backend Running"}

@app.get("/models")
async def get_models():
    """Get available Ollama models"""
    try:
        models = await ollama_client.list_models()
        return {"models": models}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and index a document"""
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        # Read file content
        content = await file.read()
        filename = file.filename
        
        # Extract text based on file type
        if filename.endswith('.pdf'):
            text = rag_engine.extract_pdf_text(content)
        elif filename.endswith('.txt'):
            text = content.decode('utf-8')
        elif filename.endswith('.md'):
            text = content.decode('utf-8')
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")
        
        # Index the document
        doc_id = rag_engine.index_document(filename, text)
        
        # Save to database
        db.save_document(doc_id, filename, text)
        
        processing_time = time.time() - start_time
        
        return {
            "request_id": request_id,
            "document_id": doc_id,
            "filename": filename,
            "chunks": len(rag_engine.get_document_chunks(doc_id)),
            "processing_time": processing_time
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents")
async def list_documents():
    """List all uploaded documents"""
    try:
        docs = db.get_all_documents()
        return {"documents": docs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Delete a document"""
    try:
        rag_engine.remove_document(doc_id)
        db.delete_document(doc_id)
        return {"status": "deleted", "document_id": doc_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with AI assistant using RAG"""
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        # Sanitize input for PII
        sanitized_message = pii_sanitizer.sanitize(request.message)
        
        # Retrieve relevant context
        retrieval_start = time.time()
        retrieved_chunks = rag_engine.retrieve(sanitized_message, top_k=3)
        retrieval_time = time.time() - retrieval_start
        
        # Build context
        context = "\n\n".join([chunk["text"] for chunk in retrieved_chunks])
        if request.document_context:
            context = f"{request.document_context}\n\n{context}"
        
        # Generate response
        generation_start = time.time()
        response = await ollama_client.generate(
            model=request.model,
            prompt=sanitized_message,
            context=context
        )
        generation_time = time.time() - generation_start
        
        # Calculate token generation speed (approximate)
        tokens = len(response.split())
        tokens_per_second = tokens / generation_time if generation_time > 0 else 0
        
        # Save to chat history
        db.save_chat_message(request_id, sanitized_message, response, request.model)
        
        total_time = time.time() - start_time
        
        return ChatResponse(
            response=response,
            citations=[{
                "source": chunk["source"],
                "text": chunk["text"][:200] + "..."
            } for chunk in retrieved_chunks],
            metadata={
                "request_id": request_id,
                "retrieval_time": retrieval_time,
                "generation_time": generation_time,
                "total_time": total_time,
                "tokens_per_second": tokens_per_second,
                "model": request.model
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/edit")
async def edit_text(request: EditRequest):
    """Summarize or improve selected text"""
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        # Sanitize input
        sanitized_text = pii_sanitizer.sanitize(request.text)
        
        # Create prompt based on action
        if request.action == "summarize":
            prompt = f"Summarize the following text concisely:\n\n{sanitized_text}"
        elif request.action == "improve":
            prompt = f"Improve the following text for clarity and professionalism:\n\n{sanitized_text}"
        else:
            raise HTTPException(status_code=400, detail="Invalid action")
        
        # Generate response
        generation_start = time.time()
        response = await ollama_client.generate(
            model=request.model,
            prompt=prompt,
            context=""
        )
        generation_time = time.time() - generation_start
        
        tokens = len(response.split())
        tokens_per_second = tokens / generation_time if generation_time > 0 else 0
        
        total_time = time.time() - start_time
        
        return {
            "request_id": request_id,
            "result": response,
            "metadata": {
                "action": request.action,
                "generation_time": generation_time,
                "total_time": total_time,
                "tokens_per_second": tokens_per_second,
                "model": request.model
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/context-usage")
async def get_context_usage(document_length: int, model: str = "llama3"):
    """Calculate context window usage"""
    try:
        # Get model context window size
        model_info = await ollama_client.get_model_info(model)
        context_window = model_info.get("context_length", 4096)
        
        # Estimate tokens (rough approximation: 1 token ≈ 4 characters)
        estimated_tokens = document_length // 4
        
        # Get RAG context size
        rag_tokens = rag_engine.get_average_context_size()
        
        total_tokens = estimated_tokens + rag_tokens
        usage_percentage = (total_tokens / context_window) * 100
        
        return {
            "context_window": context_window,
            "document_tokens": estimated_tokens,
            "rag_tokens": rag_tokens,
            "total_tokens": total_tokens,
            "usage_percentage": min(usage_percentage, 100)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        ollama_status = await ollama_client.health_check()
        return {
            "status": "healthy",
            "ollama": ollama_status,
            "database": db.is_connected(),
            "rag_engine": rag_engine.is_ready()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
