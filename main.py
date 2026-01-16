from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.endpoints import router as api_router
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Customer Service API")

# CORS setup for Frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, verify the frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    os.makedirs("data", exist_ok=True)
    print("AI Customer Service API Started")

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "ai-customer-service"}
