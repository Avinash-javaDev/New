from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from app.api import router

app = FastAPI()

# Enable CORS for embedding in websites
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load policy on startup
@app.on_event("startup")
def load_policy():
    """Load policy data into vectorstore when app starts"""
    try:
        from app.vectorstore import get_index
        
        # Read policy from file
        with open("data/policy.txt", "r", encoding="utf-8") as f:
            policy_text = f.read()
        
        # Add to vectorstore
        index = get_index()
        index.upsert([{
            "id": "policy_1",
            "text": policy_text,
            "metadata": {
                "doc_id": "policy_1",
                "type": "policy",
                "org_id": "org_default",
                "text": policy_text
            },
            "vector": [0.0] * 768
        }])
        
        print("✅ Policy loaded successfully!")
    except Exception as e:
        print(f"⚠️ Could not load policy: {e}")

# Root endpoint
@app.get("/")
def root():
    return {
        "message": "RAG Chatbot API",
        "endpoints": {
            "chat": "POST /rag/chat - Send a chat query",
            "ui": "GET /rag/ui - Chat UI (embed in your website)"
        }
    }

# Include the API router
app.include_router(router)

