from chroma_client import collection
from embedder import get_embedding

queries = [
    "python developer",
    "Java React TypeScript",
    "restaurant waiter",
    "RESTful API microservice"
]

print("=== Search Results ===\n")
for query in queries:
    query_embedding = get_embedding(query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=5
    )

    print(f"Query: '{query}'")
    for i, cv_id in enumerate(results['ids'][0]):
        distance = results['distances'][0][i]
        print(f"  CV {cv_id}: distance = {distance:.4f}")
    print()
