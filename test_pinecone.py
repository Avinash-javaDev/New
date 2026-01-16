from app.vectorstore import get_index

index = get_index()
stats = index.describe_index_stats()
print(stats)
index.query(
    vector=embedding,
    top_k=5,
    include_metadata=True
)


#from app.vectorstore import get_vectorstore

#vs = get_vectorstore()
#print(vs)
