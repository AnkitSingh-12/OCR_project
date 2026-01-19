"""Simple in-memory document storage for uploaded documents."""
import uuid
from datetime import datetime
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class DocumentStore:
    """In-memory storage for uploaded documents and their OCR text."""
    
    def __init__(self):
        """Initialize the document store."""
        self._documents: Dict[str, dict] = {}
    
    def store_document(
        self,
        ocr_text: str,
        filename: str,
        doc_type: Optional[str] = None
    ) -> str:
        """Store a document and return its ID.
        
        Args:
            ocr_text: Extracted text from the document
            filename: Original filename
            doc_type: Optional document type (invoice, resume, visiting_card)
            
        Returns:
            Document ID (UUID)
        """
        doc_id = str(uuid.uuid4())
        
        self._documents[doc_id] = {
            'ocr_text': ocr_text,
            'filename': filename,
            'doc_type': doc_type,
            'upload_time': datetime.now(),
            'text_length': len(ocr_text)
        }
        
        logger.info(f"Stored document {doc_id}: {filename} ({len(ocr_text)} chars)")
        return doc_id
    
    def get_document(self, doc_id: str) -> Optional[dict]:
        """Retrieve a document by ID.
        
        Args:
            doc_id: Document ID
            
        Returns:
            Document data or None if not found
        """
        return self._documents.get(doc_id)
    
    def get_ocr_text(self, doc_id: str) -> Optional[str]:
        """Get just the OCR text for a document.
        
        Args:
            doc_id: Document ID
            
        Returns:
            OCR text or None if not found
        """
        doc = self._documents.get(doc_id)
        return doc['ocr_text'] if doc else None
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document.
        
        Args:
            doc_id: Document ID
            
        Returns:
            True if deleted, False if not found
        """
        if doc_id in self._documents:
            del self._documents[doc_id]
            logger.info(f"Deleted document {doc_id}")
            return True
        return False
    
    def list_documents(self) -> Dict[str, dict]:
        """List all stored documents.
        
        Returns:
            Dictionary of document IDs to metadata (without OCR text)
        """
        return {
            doc_id: {
                'filename': doc['filename'],
                'doc_type': doc['doc_type'],
                'upload_time': doc['upload_time'],
                'text_length': doc['text_length']
            }
            for doc_id, doc in self._documents.items()
        }
    
    def clear_all(self):
        """Clear all documents from storage."""
        count = len(self._documents)
        self._documents.clear()
        logger.info(f"Cleared {count} documents from storage")


# Global document store instance
document_store = DocumentStore()
