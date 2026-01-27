from openai import OpenAI
from app.config import OPENAI_API_KEY
from app.vectorstore import get_index

client = OpenAI(api_key=OPENAI_API_KEY)

def chunk_text(text, chunk_size=500, overlap=100):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks

def ingest_file(path, metadata):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    chunks = chunk_text(text)

    vectors = []
    for i, chunk in enumerate(chunks):
        embedding = client.embeddings.create(
            model="text-embedding-3-small",
            input=chunk
        ).data[0].embedding

        vectors.append({
            "id": f"{metadata['doc_id']}_{i}",
            "values": embedding,
            "metadata": {
                **metadata,
                "text": chunk
            }
        })

    # Upsert vectors to the configured vector database
    index = get_index()
    index.upsert(vectors=vectors)
