from fastapi import APIRouter
from pydantic import BaseModel
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer

router = APIRouter()

# Load model and ChromaDB
model = SentenceTransformer('all-MiniLM-L6-v2')
CHROMA_PATH = Path(__file__).parent.parent.parent.parent / "embedding-service" / "chroma_data"
client = chromadb.PersistentClient(path=str(CHROMA_PATH))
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
    for i, cv_id in enumerate(results['ids'][0]):
        matches.append({
            "cv_id": int(cv_id),
            "distance": results['distances'][0][i],
            "text_preview": results['documents'][0][i][:200] + "..."
        })

    return {"query": request.query, "matches": matches}
