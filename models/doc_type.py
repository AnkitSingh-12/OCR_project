"""Document type definitions."""
from enum import Enum


class DocType(str, Enum):
    """Supported document types for extraction."""
    invoice = "invoice"
    resume = "resume"
    visiting_card = "visiting_card"
