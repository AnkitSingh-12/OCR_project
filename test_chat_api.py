"""Test script for the chat-based document Q&A API."""
import requests
import json
import sys
from pathlib import Path


API_URL = "http://localhost:8000"


def test_health():
    """Test the health endpoint."""
    print("=" * 60)
    print("Testing health endpoint...")
    print("=" * 60)
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
    return response.status_code == 200


def upload_document(file_path: str, doc_type: str = None):
    """Upload a document and get document ID.
    
    Args:
        file_path: Path to the document file
        doc_type: Optional document type (invoice, resume, visiting_card)
        
    Returns:
        Document ID if successful, None otherwise
    """
    print("=" * 60)
    print(f"Uploading document: {file_path}")
    print("=" * 60)
    
    if not Path(file_path).exists():
        print(f"❌ Error: File not found: {file_path}\n")
        return None
    
    with open(file_path, 'rb') as f:
        files = {'file': (Path(file_path).name, f)}
        data = {}
        if doc_type:
            data['doc_type'] = doc_type
        
        response = requests.post(f"{API_URL}/upload", files=files, data=data)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        if result['success']:
            print(f"✅ Upload successful!")
            print(f"Document ID: {result['document_id']}")
            print(f"Filename: {result['filename']}")
            print(f"Text length: {result['text_length']} characters")
            print(f"\nPreview:\n{result['text_preview']}\n")
            return result['document_id']
        else:
            print(f"❌ Upload failed: {result.get('error')}\n")
            return None
    else:
        print(f"❌ Error: {response.text}\n")
        return None


def ask_question(document_id: str, question: str):
    """Ask a question about an uploaded document.
    
    Args:
        document_id: Document ID from upload
        question: Question to ask
        
    Returns:
        Answer if successful, None otherwise
    """
    print("=" * 60)
    print(f"Question: {question}")
    print("=" * 60)
    
    data = {
        'document_id': document_id,
        'question': question
    }
    
    response = requests.post(f"{API_URL}/chat", json=data)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        if result['success']:
            print(f"✅ Answer:\n{result['answer']}\n")
            return result['answer']
        else:
            print(f"❌ Error: {result.get('error')}\n")
            return None
    else:
        print(f"❌ Error: {response.text}\n")
        return None


def list_documents():
    """List all uploaded documents."""
    print("=" * 60)
    print("Listing all documents...")
    print("=" * 60)
    
    response = requests.get(f"{API_URL}/documents")
    
    if response.status_code == 200:
        docs = response.json()
        if docs:
            print(f"Found {len(docs)} document(s):\n")
            for doc_id, info in docs.items():
                print(f"ID: {doc_id}")
                print(f"  Filename: {info['filename']}")
                print(f"  Type: {info.get('doc_type', 'unknown')}")
                print(f"  Text length: {info['text_length']} chars")
                print(f"  Uploaded: {info['upload_time']}\n")
        else:
            print("No documents uploaded yet.\n")
    else:
        print(f"❌ Error: {response.text}\n")


def main():
    """Main test function."""
    print("\n" + "=" * 60)
    print("Document Q&A API Test")
    print("=" * 60 + "\n")
    
    # Test health endpoint
    if not test_health():
        print("⚠️  Warning: Health check failed. Make sure:")
        print("  1. The API server is running (uvicorn main:app --reload)")
        print("  2. Ollama is installed and running")
        print("  3. Phi-3 model is downloaded (ollama pull phi3)")
        return
    
    # Check for command line arguments
    if len(sys.argv) < 2:
        print("Usage: python test_chat_api.py <document_path> [question1] [question2] ...")
        print("\nExample:")
        print("  python test_chat_api.py resume.pdf \"What's the person's name?\" \"What skills do they have?\"")
        print("\nOr just upload:")
        print("  python test_chat_api.py invoice.pdf")
        return
    
    file_path = sys.argv[1]
    
    # Upload document
    doc_id = upload_document(file_path)
    
    if not doc_id:
        print("❌ Upload failed. Exiting.")
        return
    
    # Ask questions if provided
    if len(sys.argv) > 2:
        questions = sys.argv[2:]
        for question in questions:
            ask_question(doc_id, question)
    else:
        # Interactive mode - ask sample questions
        print("=" * 60)
        print("No questions provided. Here are some examples:")
        print("=" * 60)
        print("\nFor a resume, try:")
        print("  - What's the person's name?")
        print("  - What companies did they work for?")
        print("  - What are their skills?")
        print("\nFor an invoice, try:")
        print("  - What's the total amount?")
        print("  - Who is the vendor?")
        print("  - What's the invoice number?")
        print("\nFor a visiting card, try:")
        print("  - What's the person's email?")
        print("  - What company do they work for?")
        print("  - What's their phone number?")
        print("\nRun the script again with questions as arguments!")
    
    # List all documents
    print()
    list_documents()


if __name__ == "__main__":
    main()
