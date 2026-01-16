from openai import OpenAI
from pinecone import Pinecone
from app.config import OPENAI_API_KEY, PINECONE_API_KEY, PINECONE_INDEX

client = OpenAI(api_key=OPENAI_API_KEY)
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX)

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

    index.upsert(vectors=vectors)
