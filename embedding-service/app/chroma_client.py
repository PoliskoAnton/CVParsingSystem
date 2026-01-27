import chromadb
from pathlib import Path

# Store ChromaDB data in the embedding-service directory
CHROMA_PATH = Path(__file__).parent.parent / "chroma_data"

client = chromadb.PersistentClient(path=str(CHROMA_PATH))
collection = client.get_or_create_collection(name="cv_embeddings")

def store_embedding(cv_id: int, text: str, embedding: list):
    collection.add(
        ids=[str(cv_id)],
        embeddings=[embedding],
        documents=[text],
        metadatas=[{"cv_id": cv_id}]
    )

def search_similar(query_embedding: list, n_results: int = 5):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )
    return results
