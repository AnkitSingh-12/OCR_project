"""OCR service using EasyOCR for text extraction."""
import easyocr
from PIL import Image
import numpy as np
from typing import Union, Optional
import logging
import os

logger = logging.getLogger(__name__)


class OCRService:
    """Service for extracting text from images using EasyOCR."""
    
    def __init__(self, lang: str = 'en'):
        """Initialize OCR service.
        
        Args:
            lang: Language code for OCR (default: 'en')
        """
        logger.info(f"Initializing EasyOCR with language: {lang}")
        # Initialize EasyOCR reader. It downloads models on first run (~100MB).
        # We disable GPU (CUDA) since we are on Mac CPU.
        self.reader = easyocr.Reader([lang], gpu=False)
    
    def extract_text_from_pdf_digital(self, pdf_path: str) -> str:
        """Extract text from a digital PDF using pdfminer.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text as string
        """
        try:
            from pdfminer.high_level import extract_text as pdf_extract
            logger.info(f"Attempting digital extraction with pdfminer: {pdf_path}")
            text = pdf_extract(pdf_path)
            return text.strip()
        except Exception as e:
            logger.error(f"pdfminer extraction failed: {str(e)}")
            return ""

    def extract_text(
        self, 
        image: Union[str, Image.Image, np.ndarray],
        doc_type: Optional[str] = None
    ) -> str:
        """Extract text using hybrid strategy (pdfminer + EasyOCR).
        
        Args:
            image: Path to file, PIL Image, or numpy array
            doc_type: Optional hint (invoice always uses OCR)
            
        Returns:
            Extracted text as string
        """
        try:
            import time
            from PIL import ImageEnhance
            start_time = time.time()
            
            # Hybrid Logic Selection
            is_pdf = isinstance(image, str) and image.lower().endswith('.pdf')
            is_invoice = doc_type == 'invoice'
            
            # Scenario 1: PDF that is NOT an invoice -> Try digital extraction first
            if is_pdf and not is_invoice:
                logger.info("Hybrid Strategy: Digital PDF detected. Trying pdfminer...")
                pdf_text = self.extract_text_from_pdf_digital(image)
                
                # If we got significant text, return it (Fast path)
                if pdf_text and len(pdf_text.strip()) > 50:
                    logger.info(f"Digital extraction successful ({len(pdf_text)} chars). Total time: {time.time() - start_time:.2f}s")
                    return pdf_text
                
                logger.info("Digital extraction returned little/no text. Falling back to OCR...")

            # Scenario 2: Invoice or Scanned PDF or Image -> Use EasyOCR
            # Convert to image if needed
            if isinstance(image, str):
                if image.lower().endswith('.pdf'):
                    logger.info(f"Converting PDF to image for OCR: {image} (DPI=300 for accuracy)")
                    from pdf2image import convert_from_path
                    # For invoices and hard-to-read docs, 300 DPI is best
                    images = convert_from_path(image, first_page=1, last_page=1, dpi=300)
                    if not images:
                        raise Exception("Failed to convert PDF to image")
                    img = images[0]
                else:
                    img = Image.open(image)
            elif isinstance(image, Image.Image):
                img = image
            else:
                img = Image.fromarray(image)

            # Enhancement for OCR accuracy (EasyOCR likes contrast)
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.2)
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(1.1)
            
            # EasyOCR can take PIL images directly or numpy arrays
            img_array = np.array(img.convert('RGB'))
            
            # OCR Extraction
            ocr_start = time.time()
            logger.info(f"Extracting text with EasyOCR (Size: {img.size})...")
            # detail=0 returns only the text as strings
            result = self.reader.readtext(img_array, detail=0)
            logger.info(f"EasyOCR took {time.time() - ocr_start:.2f}s")
            
            text = '\n'.join(result).strip()
            
            total_time = time.time() - start_time
            logger.info(f"Extraction complete! Total time: {total_time:.2f}s. Extracted {len(text)} characters.")
            return text
            
        except Exception as e:
            logger.error(f"Hybrid extraction failed: {str(e)}")
            raise Exception(f"Failed to extract text: {str(e)}")

