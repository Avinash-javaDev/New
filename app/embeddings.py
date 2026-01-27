from openai import OpenAI
from app.config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else OpenAI()

def embed(text):
    """
    Create embeddings for text.
    Without OpenAI API, return dummy embeddings.
    The vectorstore will match by content anyway.
    """
    # Return dummy vector - vectorstore will do keyword matching instead
    return [0.0] * 768  # 768-dim vector of zeros (placeholder)
