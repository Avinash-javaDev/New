# RAG Chatbot - Website Integration Guide

This chatbot queries your database and returns answers based on stored documents. It has been refactored to remove Pinecone and instead use MongoDB for vector storage.

## How to Use

### 1. **Start the Server**

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The server will be available at `http://127.0.0.1:8000`

### 2. **API Endpoints**

#### Chat Endpoint
```
POST /rag/chat
```

**Parameters:**
- `query` (string): The user's question
- `org_id` (string): Organization ID
- `session_id` (string): Session ID for conversation history

**Response:**
```json
{
  "answer": "The answer to your question...",
  "session_id": "session_123"
}
```

**Example:**
```bash
curl -X POST "http://127.0.0.1:8000/rag/chat?query=What%20is%20the%20refund%20policy&org_id=org_default&session_id=session_123"
```

#### UI Endpoint
```
GET /ui
```

Returns a standalone chatbot UI that can be opened in a browser at:
```
http://127.0.0.1:8000/rag/ui
```

---

## Embedding Chatbot in Your Website

You have 3 options to embed the chatbot:

### Option 1: **Embed as Iframe**

```html
<iframe 
    src="http://your-server.com:8000/rag/ui" 
    width="500" 
    height="600" 
    frameborder="0"
    style="border-radius: 12px; box-shadow: 0 10px 40px rgba(0,0,0,0.2);">
</iframe>
```

### Option 2: **Use Standalone HTML File**

Open `chatbot-widget.html` directly in your browser or serve it from your website.

Update the `API_BASE` variable in the HTML file to point to your server:

```javascript
const API_BASE = 'http://your-server.com:8000';
```

### Option 3: **Custom Integration**

Copy the chatbot UI code from `chatbot-widget.html` and integrate it into your website. Make sure to:

1. Update `API_BASE` to your server URL
2. Update `orgId` to match your organization
3. Ensure CORS is enabled on your backend (already done)

---

## Database Setup

### Initialize MongoDB

Make sure MongoDB is running and configure your `.env` file:

```env
MONGO_URI=mongodb://localhost:27017/
OPENAI_API_KEY=your_openai_api_key_here
```

### Ingest Documents

To add documents to the chatbot's knowledge base, create a document in MongoDB:

```python
from app.ingest import ingest_file

# Ingest a text file
ingest_file("path/to/your/policy.txt", {
    "org_id": "org_default",
    "doc_id": "policy_001",
    "source": "policy.txt"
})
```

---

## Architecture

- **Frontend**: HTML/CSS/JavaScript chatbot UI (can be embedded anywhere)
- **Backend**: FastAPI server with RAG chain
- **Database**: MongoDB for storing documents and vectors
- **Embeddings**: OpenAI text-embedding-3-small
- **LLM**: OpenAI GPT models

---

## Configuration

### Important Files

- `app/main.py` - FastAPI app setup with CORS enabled
- `app/api.py` - API routes for chat and UI
- `app/vectorstore.py` - MongoDB vector storage
- `app/retriever.py` - Document retrieval logic
- `app/chain.py` - LLM chain for answer generation
- `chatbot-widget.html` - Standalone chatbot UI

### Update API URL

When deploying to production, update the API URL in:
1. `chatbot-widget.html` (line with `const API_BASE`)
2. Any frontend code integrating the chatbot

---

## Example: Complete Flow

1. **Start Server**
   ```bash
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

2. **Ingest Documents** (from your admin panel)
   ```python
   ingest_file("data/policy.txt", {"org_id": "org_default", "doc_id": "policy"})
   ```

3. **Embed in Website**
   ```html
   <iframe src="http://your-server.com:8000/rag/ui" width="500" height="600"></iframe>
   ```

4. **Users Ask Questions**
   - Questions are sent to `/rag/chat` endpoint
   - Documents are retrieved from MongoDB
   - LLM generates answers
   - Response is shown to user

---

## Production Deployment

For production:
1. Set up proper CORS origins (instead of `*`)
2. Use environment variables for configuration
3. Set up proper authentication/authorization
4. Use a production ASGI server (gunicorn + uvicorn)
5. Enable HTTPS

Example with Gunicorn:
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:8000
```

---

## Troubleshooting

**Chatbot not connecting**: Check that the `API_BASE` URL is correct and the server is running.

**No answers returned**: Make sure documents have been ingested into the database.

**CORS errors**: CORS is already enabled. If issues persist, check your browser console for details.

**Database errors**: Verify MongoDB is running and `MONGO_URI` is correctly set in `.env`.
