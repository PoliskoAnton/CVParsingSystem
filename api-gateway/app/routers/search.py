import os
from fastapi import APIRouter
from pydantic import BaseModel
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer

router = APIRouter()

# Load model and ChromaDB
model = SentenceTransformer('all-MiniLM-L6-v2')

# Use environment variable for Docker, fallback to relative path for local dev
CHROMA_PATH = os.getenv("CHROMA_PATH", str(Path(__file__).parent.parent.parent.parent / "embedding-service" / "chroma_data"))
client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(name="cv_embeddings")


class SearchRequest(BaseModel):
    query: str
    n_results: int = 5


@router.post("/")
async def search_cvs(request: SearchRequest):
    # Generate embedding for search query
    query_embedding = model.encode(request.query).tolist()

    # Search in ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=request.n_results
    )

    # Format results
    matches = []
    for i, doc_id in enumerate(results['ids'][0]):
        # Use metadata for cv_id (more reliable than parsing ID string)
        metadata = results['metadatas'][0][i] if results.get('metadatas') else {}
        cv_id = metadata.get('cv_id') or int(doc_id.split('_')[0])
        section = metadata.get('section', 'unknown')
        matches.append({
            "cv_id": int(cv_id),
            "section": section,
            "chunk_id": doc_id,
            "distance": results['distances'][0][i],
            "text_preview": results['documents'][0][i][:200] + "..."
        })

    return {"query": request.query, "matches": matches}
