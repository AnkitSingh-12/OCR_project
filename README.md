# Document Extraction System

A powerful document extraction system that uses **100% free and open-source tools** to extract structured data from invoices, resumes, and visiting cards.

## 🚀 Features

- **OCR Text Extraction**: Uses PaddleOCR (completely free, no installation required)
- **Structured Data Extraction**: Uses Ollama with local LLM models (free, runs locally)
- **Multiple Document Types**: Supports invoices, resumes, and visiting cards
- **REST API**: FastAPI-based API for easy integration
- **No Paid Services**: Everything runs locally on your machine

## 📋 Prerequisites

### 1. Install Ollama

Download and install Ollama from: https://ollama.ai

**macOS/Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### 2. Download LLM Model

```bash
# Download Phi-3 Mini (recommended - smaller and faster)
ollama pull phi3

# Or use Llama 3.2 (larger, potentially more accurate)
ollama pull llama3.2
```

## 🛠️ Installation

1. **Clone or navigate to the project directory:**
```bash
cd /Users/ankitsingh/OCR_project
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment (optional):**
```bash
cp .env.example .env
# Edit .env if needed (e.g., to change the model)
```

## 🚀 Usage

### Start the API Server

```bash
uvicorn main:app --reload
```

The API will be available at: `http://localhost:8000`

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Test the API

```bash
# Test with an invoice
python test_api.py path/to/invoice.png invoice

# Test with a resume
python test_api.py path/to/resume.pdf resume

# Test with a visiting card
python test_api.py path/to/card.jpg visiting_card
```

### Example API Request

**Using cURL:**
```bash
curl -X POST "http://localhost:8000/extract" \
  -F "file=@invoice.png" \
  -F "doc_type=invoice" \
  -F "include_ocr_text=false"
```

**Using Python:**
```python
import requests

with open('invoice.png', 'rb') as f:
    files = {'file': f}
    data = {'doc_type': 'invoice'}
    response = requests.post('http://localhost:8000/extract', files=files, data=data)
    
print(response.json())
```

## 📊 Supported Document Types

### 1. Invoice
Extracts:
- Invoice number, dates
- Vendor and customer information
- Line items with quantities and prices
- Totals, tax, currency
- Payment terms

### 2. Resume
Extracts:
- Personal information (name, email, phone)
- Work experience
- Education
- Skills and certifications
- Projects and languages

### 3. Visiting Card
Extracts:
- Name and job title
- Company information
- Contact details (email, phone, mobile)
- Address and website
- Social media links

## 🏗️ Project Structure

```
OCR_project/
├── models/
│   ├── __init__.py
│   └── doc_type.py          # Document type definitions and instructions
├── services/
│   ├── __init__.py
│   ├── ocr_service.py       # Tesseract OCR service
│   └── llm_service.py       # Ollama LLM service
├── utils/
│   ├── __init__.py
│   └── image_utils.py       # Image preprocessing utilities
├── main.py                  # FastAPI application
├── schemas.py               # Pydantic models
├── test_api.py              # Test script
├── requirements.txt         # Python dependencies
├── .env.example             # Environment configuration template
└── README.md                # This file
```

## 🔧 Configuration

### Change LLM Model

Edit `.env` or modify `main.py`:
```python
llm_service = LLMService(model="llama3.2")  # or "phi3", "mistral", etc.
```

## 🐛 Troubleshooting

### "Model not found" error
```bash
# Make sure you've downloaded the model
ollama pull phi3
```

### PaddleOCR installation issues
```bash
# If you encounter issues, try installing with specific versions
pip install paddlepaddle==2.6.0 paddleocr==2.7.0.3
```

### Poor OCR quality
- Ensure images are high resolution and clear
- Try preprocessing the image (enabled by default)
- Check that text is not too small or blurry

### LLM extraction errors
- Try a different model (phi3 vs llama3.2)
- Ensure the OCR text is clear and readable
- Check Ollama is running: `ollama list`

## 📝 License

This project uses only free and open-source tools:
- PaddleOCR: Apache 2.0 License
- Ollama: MIT License
- FastAPI: MIT License

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📧 Support

For issues or questions, please check:
1. API documentation at `/docs`
2. PaddleOCR documentation: https://github.com/PaddlePaddle/PaddleOCR
3. Ollama documentation: https://ollama.ai
