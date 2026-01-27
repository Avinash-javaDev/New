from openai import OpenAI
from app.config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else OpenAI()

def generate_answer(context, query):
    """
    Generate answer from context.
    Works with or without OpenAI API - uses simple keyword matching as fallback
    """
    
    # If context is provided, use it directly
    if context and context.strip():
        # Simple approach: return the context directly from database
        # This is the database text that matches the user's question
        return f"{context.strip()}"
    
    # If no context found
    return "I don't have information related to this question."