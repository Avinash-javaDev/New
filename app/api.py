from fastapi import APIRouter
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