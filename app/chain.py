from openai import OpenAI

client = OpenAI()

def generate_answer(context, query):
    prompt = f"""
You are a helpful CRM assistant.

Answer the question strictly using the context.
If the answer is not in the context, say:
"I don't have information related to this question."

Context:
{context}

Question:
{query}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    return response.choices[0].message.content.strip()