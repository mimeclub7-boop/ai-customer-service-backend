from fastapi import APIRouter, UploadFile, File, HTTPException, Request, Depends, Body
from pydantic import BaseModel
from core.rag import ingest_file, get_query_engine
from core.auth import get_api_key, generate_api_key, load_keys
from core.documents import add_document, load_documents, delete_document
import shutil
import os
from fastapi.responses import StreamingResponse

router = APIRouter()

# --- Public/Admin Endpoints for Keys ---
@router.post("/admin/generate-key")
async def create_key(name: str = Body(..., embed=True)):
    key = generate_api_key(name)
    return {"api_key": key, "name": name}

@router.get("/admin/keys")
async def list_keys():
    raw = load_keys()
    return [{"key": k, "name": v["name"]} for k, v in raw.items()]

# --- Document Management ---
@router.get("/documents")
async def list_documents(api_key: str = Depends(get_api_key)):
    """List all uploaded documents."""
    return load_documents()

@router.delete("/documents/{doc_id}")
async def remove_document(doc_id: int, api_key: str = Depends(get_api_key)):
    """Delete a document (metadata only; ChromaDB data persists)."""
    docs = delete_document(doc_id)
    return {"status": "success", "remaining_documents": len(docs)}

# --- Protected RAG Endpoints ---
@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    api_key: str = Depends(get_api_key) 
):
    UPLOAD_DIR = "data/uploads"
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        num_docs = ingest_file(file_path)
        
        # Track document metadata
        doc = add_document(file.filename, num_docs)
        
        return {
            "filename": file.filename, 
            "status": "success", 
            "message": f"Processed {num_docs} document chunks.",
            "document": doc
        }
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat")
async def chat(
    request: Request,
    api_key: str = Depends(get_api_key)
):
    try:
        body = await request.json()
        messages = body.get("messages", [])
        
        if not messages:
             raise HTTPException(status_code=400, detail="No messages provided")

        last_message = messages[-1]['content']
        
        engine = get_query_engine()
        response = engine.query(last_message)
        
        def response_generator():
            for token in response.response_gen:
                yield token

        return StreamingResponse(response_generator(), media_type="text/plain")
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
