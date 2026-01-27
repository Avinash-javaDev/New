from openai import OpenAI
import json
from app.config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else OpenAI()

def classify_intent(query, history):
    """
    Classify user intent.
    Without OpenAI, default to KNOWLEDGE_QUERY (search in database)
    """
    # Simple approach: always use KNOWLEDGE_QUERY to search database
    # This works with or without OpenAI API
    return {"intent": "KNOWLEDGE_QUERY"}
