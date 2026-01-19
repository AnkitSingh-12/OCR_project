"""FastAPI application for document extraction."""
import logging
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from typing import Optional
import tempfile
import os

from models.doc_type import DocType
from services.ocr_service import OCRService
from services.llm_service import LLMService
from schemas import UploadResponse, ChatRequest, ChatResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Document Intelligence API",
    description="Conversational extraction from any document",
    version="2.0.0"
)

# Initialize services
ocr_service = OCRService(lang='en')
llm_service = LLMService(model="phi3")

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "document-intelligence"}

@app.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(..., description="Document file (PNG, JPG, JPEG, PDF)"),
    doc_type: Optional[DocType] = Form(None, description="Optional document type hint")
):
    """Upload a document for Q&A."""
    temp_file_path = None
    try:
        allowed_extensions = ['.png', '.jpg', '.jpeg', '.pdf']
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(status_code=400, detail="Unsupported file type.")
        
        logger.info(f"Uploading: {file.filename}")
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        ocr_text = ocr_service.extract_text(temp_file_path, doc_type=doc_type.value if doc_type else None)
        
        if not ocr_text or len(ocr_text.strip()) < 10:
            raise HTTPException(status_code=400, detail="Insufficient text extracted.")
        
        from services.document_store import document_store
        doc_id = document_store.store_document(
            ocr_text=ocr_text,
            filename=file.filename,
            doc_type=doc_type.value if doc_type else None
        )
        
        return UploadResponse(
            success=True,
            document_id=doc_id,
            filename=file.filename,
            text_preview=ocr_text[:200] + "...",
            text_length=len(ocr_text)
        )
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)

@app.post("/chat", response_model=ChatResponse)
async def chat_with_document(request: ChatRequest):
    """Ask a question about an uploaded document."""
    from services.document_store import document_store
    doc = document_store.get_document(request.document_id)
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    
    answer = llm_service.answer_question(
        ocr_text=doc['ocr_text'],
        question=request.question,
        doc_type=doc.get('doc_type')
    )
    
    return ChatResponse(
        success=True,
        answer=answer,
        document_id=request.document_id,
        question=request.question
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
