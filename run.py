#!/usr/bin/env python
"""Start the FastAPI server and display the port number."""
import os
import uvicorn
from dotenv import load_dotenv

load_dotenv()

# Get port from environment or default to 8000
PORT = int(os.getenv("PORT", 8000))
HOST = os.getenv("HOST", "127.0.0.1")

if __name__ == "__main__":
    print("=" * 50)
    print(f"🚀 Starting FastAPI server...")
    print(f"📍 Server running on: http://{HOST}:{PORT}")
    print(f"📖 API docs: http://{HOST}:{PORT}/docs")
    print(f"🔧 Port number: {PORT}")
    print("=" * 50)
    print()
    
    uvicorn.run(
        "app.main:app",
        host=HOST,
        port=PORT,
        reload=True
    )