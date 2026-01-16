from openai import OpenAI
import json

client = OpenAI()

def classify_intent(query, history):
    prompt = f"""
You are an intent router for a CRM AI assistant.

Classify the user query into exactly ONE of:
CLIENT_LOOKUP
KNOWLEDGE_QUERY
FOLLOW_UP
OUT_OF_SCOPE

Return JSON only in this format:
{{"intent": "<INTENT>"}}

Conversation history:
{history}

User query:
{query}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        content = response.choices[0].message.content.strip()
        data = json.loads(content)

        if "intent" not in data:
            raise ValueError("Missing intent")

        return data

    except Exception:
        return {"intent": "KNOWLEDGE_QUERY"}
