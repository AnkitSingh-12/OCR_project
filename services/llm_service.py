"""LLM service using Ollama for structured data extraction."""
import json
import logging
from typing import Dict, Any, Optional
import ollama

from models.doc_type import DocType

logger = logging.getLogger(__name__)


class LLMService:
    """Service for extracting structured data using local LLM via Ollama."""
    
    def __init__(self, model: str = "llama3.2"):
        """Initialize LLM service.
        
        Args:
            model: Ollama model name (default: llama3.2)
        """
        self.model = model
        logger.info(f"Initialized LLM service with model: {model}")
    
    def answer_question(
        self,
        ocr_text: str,
        question: str,
        doc_type: Optional[str] = None
    ) -> str:
        """Answer a question about a document using the LLM.
        
        Args:
            ocr_text: OCR text from the document
            question: User's question
            doc_type: Optional document type for context
            
        Returns:
            Answer as a string
            
        Raises:
            Exception: If answer generation fails
        """
        try:
            # 1. Identify context-specific guidance
            context_guidance = ""
            if doc_type == "resume":
                context_guidance = """
                - Identifying professional experience and skill sets.
                - Summarizing career progression.
                - Extracting contact details and education."""
            elif doc_type == "invoice":
                context_guidance = """
                - Pinpointing billing entities (Vendor vs Customer).
                - Identifying dates, amounts, taxes, and total balance.
                - Itemizing line items if requested."""
            elif doc_type == "visiting_card":
                context_guidance = """
                - Extracting names, job titles, and company affiliations.
                - Mapping phone numbers, emails, and social media handles."""
            else:
                context_guidance = """
                - Providing high-level summaries.
                - Extracting specific facts accurately.
                - Identifying the nature of the document."""

            prompt = f"""You are a World-Class Document Intelligence Analyst. 
The following text was extracted from a document{f' (identified as a {doc_type})' if doc_type else ''}.
Your goal is to fulfill the User Request with perfect accuracy and professional clarity.

DOCUMENT TEXT:
---
{ocr_text}
---

USER REQUEST: {question}

OPERATIONAL GUIDELINES:
1. **Context Awareness**: {context_guidance}
2. **Fact First**: Only use information explicitly found in the document text. Do not assume or hallucinate.
3. **Response Strategy**:
   - For specific questions (e.g. "What is the date?"): Give a **short, direct answer**.
   - For broad questions (e.g. "Tell me everything", "Summarize"): Provide a **structured, categorized overview** using bold headers and bullet points.
4. **Formatting**: Use **bolding** for names, dates, amounts, and key findings.
5. **Absence of Proof**: If the document doesn't have the answer, state: "The document does not provide information regarding [User's Subject]."

ASSISTANT RESPONSE:"""

            
            logger.info(f"Answering question about {doc_type or 'document'}")
            
            # Call Ollama API
            response = ollama.chat(
                model=self.model,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ]
            )
            
            # Extract answer
            answer = response['message']['content'].strip()
            
            logger.info(f"Generated answer ({len(answer)} chars)")
            return answer
            
        except Exception as e:
            logger.error(f"Question answering failed: {str(e)}")
            raise Exception(f"Failed to answer question: {str(e)}")
    
    def check_model_availability(self) -> bool:
        """Check if the configured model is available in Ollama.
        
        Returns:
            True if model is available, False otherwise
        """
        try:
            models_response = ollama.list()
            
            # Handle the response - it has a 'models' attribute with Model objects
            available_models = []
            
            if hasattr(models_response, 'models'):
                # New Ollama API returns object with models attribute
                for model in models_response.models:
                    if hasattr(model, 'model'):
                        available_models.append(model.model)
                    elif hasattr(model, 'name'):
                        available_models.append(model.name)
            elif isinstance(models_response, dict) and 'models' in models_response:
                # Old dict-style response
                for model in models_response['models']:
                    model_name = model.get('model') or model.get('name', '')
                    available_models.append(model_name)
            
            # Check if our model is in the list (handle version tags like phi3:latest)
            is_available = any(self.model in model for model in available_models)
            
            if not is_available:
                logger.warning(f"Model {self.model} not found. Available models: {available_models}")
            else:
                logger.info(f"Model {self.model} found in available models")
            
            return is_available
            
        except Exception as e:
            logger.error(f"Failed to check model availability: {str(e)}")
            return False


