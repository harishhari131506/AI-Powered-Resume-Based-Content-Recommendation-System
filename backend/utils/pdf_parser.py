"""
PDF Parser Utility
Extracts text from uploaded PDF resumes.
"""
import PyPDF2
from io import BytesIO
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class PDFParser:
    """Handles PDF text extraction."""
    
    @staticmethod
    def extract_text_from_pdf(pdf_bytes: bytes) -> Optional[str]:
        """
        Extract text from PDF file bytes.
        
        Args:
            pdf_bytes: PDF file content as bytes
            
        Returns:
            Extracted text as string, or None if extraction fails
        """
        try:
            pdf_file = BytesIO(pdf_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            if len(pdf_reader.pages) == 0:
                logger.warning("PDF has no pages")
                return None
            
            text = ""
            for page in pdf_reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
            
            if not text.strip():
                logger.warning("No text could be extracted from PDF")
                return None
                
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            return None
    
    @staticmethod
    def validate_pdf(pdf_bytes: bytes) -> bool:
        """
        Validate if the file is a valid PDF.
        
        Args:
            pdf_bytes: File content as bytes
            
        Returns:
            True if valid PDF, False otherwise
        """
        try:
            pdf_file = BytesIO(pdf_bytes)
            PyPDF2.PdfReader(pdf_file)
            return True
        except Exception:
            return False

