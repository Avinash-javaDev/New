from openai import OpenAI
import json

client = OpenAI()

def extract_client_entities(query, history):
    prompt = f"""
Extract the client name and requested field from the conversation.

Conversation history:
{history}

User query:
{query}

Return JSON only in this format:
{{"name": string|null, "field": string|null}}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        content = response.choices[0].message.content.strip()
        data = json.loads(content)

        return {
            "name": data.get("name"),
            "field": data.get("field")
        }

    except Exception:
        return {"name": None, "field": None}
