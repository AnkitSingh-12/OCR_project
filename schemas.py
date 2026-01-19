"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict
from datetime import datetime
from models.doc_type import DocType

# Chat API Schemas

class UploadResponse(BaseModel):
    """Response model for document upload."""
    success: bool = Field(..., description="Whether upload was successful")
    document_id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Original filename")
    text_preview: str = Field(..., description="Preview of extracted text")
    text_length: int = Field(..., description="Total characters extracted")
    error: Optional[str] = Field(None, description="Error message if failed")


class ChatRequest(BaseModel):
    """Request model for chat/Q&A."""
    document_id: str = Field(..., description="Document ID from upload")
    question: str = Field(..., description="Question to ask about the document")


class ChatResponse(BaseModel):
    """Response model for chat/Q&A."""
    success: bool = Field(..., description="Whether answer generation was successful")
    answer: str = Field(..., description="Answer to the question")
    document_id: str = Field(..., description="Document ID")
    question: str = Field(..., description="Original question")
    error: Optional[str] = Field(None, description="Error message if failed")


class DocumentInfo(BaseModel):
    """Document metadata."""
    document_id: str
    filename: str
    doc_type: Optional[str] = None
    upload_time: datetime
    text_length: int


