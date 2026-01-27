from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from app.vectorstore import get_index
from app.retriever import retrieve
from app.chain import generate_answer
from app.session import get_session, save_session
from app.pii import mask_pii
from app.client_retriever import get_client_by_name
from app.formatters import format_client
from app.intent_router import classify_intent
from app.entity_extractor import extract_client_entities
from app.policy import is_sensitive

router = APIRouter(prefix="/rag")

@router.post("/chat")
def chat(query: str, org_id: str, session_id: str):
    try:
        index = get_index()

        query = mask_pii(query)

        history = get_session(session_id)
        history_text = "\n".join(
            [f"Q: {h['q']}\nA: {h['a']}" for h in history[-3:]]
        )

        intent_data = classify_intent(query, history_text)
        intent = intent_data.get("intent", "KNOWLEDGE_QUERY")

        if intent == "CLIENT_LOOKUP":
            entities = extract_client_entities(query, history_text)

            name = entities.get("name")
            field = entities.get("field")

            if not name or not field:
                return {"answer": "Please specify the client and the information you need."}

            client = get_client_by_name(org_id, name)

            if not client:
                return {"answer": "Client information not found."}

            if is_sensitive(field):
                return {"answer": "[REDACTED – Sensitive information]"}

            value = client.get(field)

            if not value:
                return {"answer": f"{field} is not available for this client."}

            answer = mask_pii(f"The {field} of {name} is {value}.")
            history.append({"q": query, "a": answer})
            save_session(session_id, history)

            return {"answer": answer, "session_id": session_id}

        matches = retrieve(index, query, org_id)

        if not matches or not matches.get("matches"):
            return {"answer": "I don't have information related to this question."}

        context = "\n".join(
            [mask_pii(m["metadata"].get("text", "")) for m in matches["matches"]]
        )

        if not context.strip():
            return {"answer": "I don't have information related to this question."}

        final_context = history_text + "\n" + context if history_text else context

        answer = generate_answer(final_context, query)
        answer = mask_pii(answer)

        history.append({"q": query, "a": answer})
        save_session(session_id, history)

        return {"answer": answer, "session_id": session_id}

    except Exception as e:
        print("RAG ERROR:", repr(e))
        return {"answer": "Something went wrong while processing your request."}

@router.get("/")
def root():
    """Welcome message"""
    return {
        "message": "RAG Chatbot API",
        "endpoints": {
            "chat": "POST /rag/chat - Send a chat query",
            "ui": "GET /ui - Chat UI (embed in your website)"
        }
    }

@router.get("/ui")
def get_ui():
    """Return the chatbot UI that can be embedded in any website"""
    from fastapi.responses import HTMLResponse
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Chatbot</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .chatbot-container {
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
            width: 100%;
            max-width: 500px;
            height: 600px;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .chatbot-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }
        .chatbot-header h1 {
            font-size: 1.5em;
            margin-bottom: 5px;
        }
        .chatbot-header p {
            font-size: 0.9em;
            opacity: 0.9;
        }
        .messages-container {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
        }
        .message {
            margin-bottom: 15px;
            display: flex;
            animation: slideIn 0.3s ease;
        }
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        .message.user {
            justify-content: flex-end;
        }
        .message.bot {
            justify-content: flex-start;
        }
        .message-content {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 12px;
            word-wrap: break-word;
        }
        .message.user .message-content {
            background: #667eea;
            color: white;
            border-bottom-right-radius: 4px;
        }
        .message.bot .message-content {
            background: white;
            color: #333;
            border: 1px solid #ddd;
            border-bottom-left-radius: 4px;
        }
        .input-container {
            padding: 20px;
            background: white;
            border-top: 1px solid #ddd;
            display: flex;
            gap: 10px;
        }
        .input-group {
            flex: 1;
            display: flex;
            gap: 10px;
        }
        input {
            flex: 1;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 6px;
            font-size: 14px;
            outline: none;
            transition: border-color 0.3s;
        }
        input:focus {
            border-color: #667eea;
        }
        input::placeholder {
            color: #999;
        }
        button {
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 600;
            transition: background 0.3s, transform 0.2s;
        }
        button:hover {
            background: #5568d3;
            transform: translateY(-2px);
        }
        button:active {
            transform: translateY(0);
        }
        button:disabled {
            background: #ccc;
            cursor: not-allowed;
            transform: none;
        }
        .loading {
            display: flex;
            gap: 4px;
            align-items: center;
        }
        .loading span {
            width: 8px;
            height: 8px;
            background: #667eea;
            border-radius: 50%;
            animation: bounce 1.4s infinite;
        }
        .loading span:nth-child(2) {
            animation-delay: 0.2s;
        }
        .loading span:nth-child(3) {
            animation-delay: 0.4s;
        }
        @keyframes bounce {
            0%, 80%, 100% {
                transform: scale(0);
            }
            40% {
                transform: scale(1);
            }
        }
        .error {
            color: #c33;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="chatbot-container">
        <div class="chatbot-header">
            <h1>💬 Chatbot</h1>
            <p>Ask me anything about our policies</p>
        </div>
        <div class="messages-container" id="messages"></div>
        <div class="input-container">
            <input 
                type="text" 
                id="queryInput" 
                placeholder="Type your question..." 
                onkeypress="handleKeyPress(event)"
            >
            <button onclick="sendMessage()">Send</button>
        </div>
    </div>

    <script>
        const API_BASE = 'http://127.0.0.1:8000';
        let sessionId = 'session_' + Math.random().toString(36).substr(2, 9);
        let orgId = 'org_default';

        function addMessage(text, isUser) {
            const messagesDiv = document.getElementById('messages');
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message ' + (isUser ? 'user' : 'bot');
            messageDiv.innerHTML = `<div class="message-content">${escapeHtml(text)}</div>`;
            messagesDiv.appendChild(messageDiv);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }

        function addLoadingMessage() {
            const messagesDiv = document.getElementById('messages');
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message bot';
            messageDiv.id = 'loading-message';
            messageDiv.innerHTML = `<div class="message-content"><div class="loading"><span></span><span></span><span></span></div></div>`;
            messagesDiv.appendChild(messageDiv);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }

        function removeLoadingMessage() {
            const loadingMsg = document.getElementById('loading-message');
            if (loadingMsg) loadingMsg.remove();
        }

        async function sendMessage() {
            const input = document.getElementById('queryInput');
            const query = input.value.trim();
            
            if (!query) return;

            addMessage(query, true);
            input.value = '';
            input.disabled = true;
            
            addLoadingMessage();

            try {
                const response = await fetch(API_BASE + '/rag/chat?query=' + encodeURIComponent(query) + '&org_id=' + encodeURIComponent(orgId) + '&session_id=' + encodeURIComponent(sessionId), {
                    method: 'POST'
                });

                removeLoadingMessage();
                const data = await response.json();

                if (data.answer) {
                    addMessage(data.answer, false);
                    if (data.session_id) {
                        sessionId = data.session_id;
                    }
                } else {
                    addMessage('Error: Could not get response', false);
                }
            } catch (error) {
                removeLoadingMessage();
                addMessage('Error: ' + error.message, false);
            } finally {
                input.disabled = false;
                input.focus();
            }
        }

        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }

        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }

        // Initial message
        addMessage('Hi! How can I help you today?', false);
        document.getElementById('queryInput').focus();
    </script>
</body>
</html>
    """
    return HTMLResponse(content=html_content)