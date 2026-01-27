from chroma_client import collection, search_similar
from embedder import get_embedding

# 1. See all stored CVs
print("=== All stored CVs ===")
all_data = collection.get()
print(f"Total CVs: {len(all_data['ids'])}")
for i, cv_id in enumerate(all_data['ids']):
    text_preview = all_data['documents'][i][:100] + "..." if all_data['documents'][i] else "No text"
    print(f"CV {cv_id}: {text_preview}")

print("\n=== Embedding dimensions ===")
if all_data['embeddings']:
    print(f"Embedding size: {len(all_data['embeddings'][0])} dimensions")

# 2. Test search
print("\n=== Search test ===")
query = "python developer"
query_embedding = get_embedding(query)
results = search_similar(query_embedding, n_results=3)

print(f"Search query: '{query}'")
print(f"Results found: {len(results['ids'][0])}")
for i, cv_id in enumerate(results['ids'][0]):
    distance = results['distances'][0][i]
    doc_preview = results['documents'][0][i][:100] + "..."
    print(f"  CV {cv_id} (distance: {distance:.4f}): {doc_preview}")
