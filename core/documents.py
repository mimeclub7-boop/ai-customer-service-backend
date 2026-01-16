import json
import os
from datetime import datetime

DOC_METADATA_FILE = "data/documents.json"

def load_documents():
    """Load document metadata."""
    if not os.path.exists(DOC_METADATA_FILE):
        return []
    with open(DOC_METADATA_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return []

def save_documents(docs):
    """Save document metadata."""
    os.makedirs("data", exist_ok=True)
    with open(DOC_METADATA_FILE, "w") as f:
        json.dump(docs, f, indent=2)

def add_document(filename, chunk_count):
    """Add a document to metadata."""
    docs = load_documents()
    doc = {
        "id": len(docs) + 1,
        "filename": filename,
        "chunk_count": chunk_count,
        "uploaded_at": datetime.now().isoformat()
    }
    docs.append(doc)
    save_documents(docs)
    return doc

def delete_document(doc_id):
    """Delete a document from metadata."""
    docs = load_documents()
    docs = [d for d in docs if d["id"] != doc_id]
    save_documents(docs)
    return docs
