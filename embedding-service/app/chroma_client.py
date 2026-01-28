import chromadb
from pathlib import Path

CHROMA_PATH = Path(__file__).parent.parent / "chroma_data"

client = chromadb.PersistentClient(path=str(CHROMA_PATH))
collection = client.get_or_create_collection(name="cv_embeddings")


def store_embedding(cv_id: int, text: str, embedding: list, section: str = "FULL_CV"):
    """Store a single chunk embedding with section metadata."""
    chunk_id = f"{cv_id}_{section}"

    # Upsert to handle duplicates
    collection.upsert(
        ids=[chunk_id],
        embeddings=[embedding],
        documents=[text],
        metadatas=[{"cv_id": cv_id, "section": section}]
    )


def store_cv_chunks(cv_id: int, chunks: list[dict], embeddings: list[list]):
    """Store multiple chunk embeddings for a CV."""
    # Add index to ensure unique IDs when there are duplicate sections
    ids = [f"{cv_id}_{i}_{chunk['section']}" for i, chunk in enumerate(chunks)]
    texts = [chunk['text'] for chunk in chunks]
    metadatas = [{"cv_id": cv_id, "section": chunk['section'], "chunk_index": i} for i, chunk in enumerate(chunks)]

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas
    )


def search_similar(query_embedding: list, n_results: int = 5):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )
    return results
