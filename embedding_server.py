from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
import numpy as np

app = FastAPI()
model = SentenceTransformer("BAAI/bge-base-zh-v1.5")

class EmbeddingRequest(BaseModel):
    input: list[str]
    model: str | None = None

@app.post("/v1/embeddings")
def embeddings(req: EmbeddingRequest):
    embeddings = model.encode(req.input, normalize_embeddings=True)
    return {
        "data": [{"embedding": emb.tolist(), "index": i} for i, emb in enumerate(embeddings)],
        "model": req.model or "bge-base-zh-v1.5"
    }