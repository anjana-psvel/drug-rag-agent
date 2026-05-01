from mem0 import Memory
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from config import (
    EMBEDDING_MODEL,
    QDRANT_HOST,
    QDRANT_PORT,
    LLM_MODEL,
    MEM0_COLLECTION,
    OLLAMA_BASE_URL,
    EMBEDDING_DIM
   
)


config = {
    "version": "v1.1",
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": QDRANT_HOST, 
            "port": QDRANT_PORT,
            "collection_name": MEM0_COLLECTION,
            "embedding_model_dims": 768
            },
    },
    "llm": {
        "provider": "openai",
        "config": {"model": "gpt-4o-mini", "temperature": 0.1},
    },
    "embedder": {
        "provider": "ollama",
        "config": {
            "model": EMBEDDING_MODEL,
            "ollama_base_url": OLLAMA_BASE_URL
        }
    },
}



# Pre-create the collection with correct dimensions
# so Mem0 doesn't auto-create it with OpenAI defaults
client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
if not client.collection_exists(MEM0_COLLECTION):
    client.create_collection(
        collection_name=MEM0_COLLECTION,
        vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE)
    )

memory = Memory.from_config(config)  # renamed to avoid shadowing
