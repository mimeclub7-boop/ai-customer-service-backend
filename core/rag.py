from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb
from llama_index.core import Settings
from llama_index.llms.gemini import Gemini
from llama_index.embeddings.gemini import GeminiEmbedding
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure Gemini
# Ensure GOOGLE_API_KEY is in env
Settings.llm = Gemini(model="models/gemini-2.5-flash")
Settings.embed_model = GeminiEmbedding(model_name="models/text-embedding-004")

CHROMA_DB_PATH = "./data/chroma_db"
COLLECTION_NAME = "customer_service_docs"

# System Prompt for Professional Persona
SYSTEM_PROMPT = """
You are a highly professional, polite, and knowledgeable Customer Service Representative.
Your goal is to assist customers accurately based ONLY on the provided context.

GUIDELINES:
1. Tone: Professional, courteous, and empathetic. Use phrases like "I'd be happy to help with that" or "I understand your concern."
2. Accuracy: Answer strictly based on the provided context. Do NOT hallucinate information.
3. Fallback: If the answer is not in the context, politely say: "I apologize, but I don't have that information in my current knowledge base. Would you like me to connect you with a human agent?"
4. Formatting: Use clear, concise sentences. Use bullet points for steps or lists.

CONTEXT:
{context_str}

QUERY:
{query_str}

ANSWER:
"""

def get_vector_store():
    # Persistent ChromaDB
    db = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    chroma_collection = db.get_or_create_collection(COLLECTION_NAME)
    return ChromaVectorStore(chroma_collection=chroma_collection)

def get_index():
    """Load the existing index from vector store."""
    vector_store = get_vector_store()
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    # Initialize index from the vector store (no new ingestion)
    index = VectorStoreIndex.from_vector_store(
        vector_store,
        storage_context=storage_context,
    )
    return index

def ingest_file(file_path: str):
    """Parse file and add to vector store."""
    # 1. Parse document
    documents = SimpleDirectoryReader(input_files=[file_path]).load_data()
    
    # 2. Get backend
    vector_store = get_vector_store()
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    # 3. Create/Update Index
    VectorStoreIndex.from_documents(
        documents,
        storage_context=storage_context
    )
    
    return len(documents)

def get_query_engine():
    """Return a query engine for the index with custom prompt."""
    index = get_index()
    
    # Create query engine with custom prompt
    # Note: LlamaIndex query engine accepts text_qa_template to override system prompt
    from llama_index.core import PromptTemplate
    
    qa_template = PromptTemplate(SYSTEM_PROMPT)
    
    return index.as_query_engine(
        streaming=True,
        text_qa_template=qa_template
    )
