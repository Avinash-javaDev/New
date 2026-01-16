from app.embeddings import embed

def retrieve(index, query, org_id, k=5):
    vector = embed(query)
    return index.query(
        vector=vector,
        top_k=k,
        include_metadata=True,
        filter={"org_id": org_id}
    )
