import faiss
import pickle
from pathlib import Path
from sentence_transformers import SentenceTransformer
import numpy as np

# -------------------------------
# Paths
# -------------------------------
INDEX_DIR = Path("app/embeddings/faiss_index")
INDEX_PATH = INDEX_DIR / "quantixone.index"
TEXTS_PATH = INDEX_DIR / "texts.pkl"

# -------------------------------
# Config
# -------------------------------
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
TOP_K = 4  # number of chunks to retrieve

# -------------------------------
# Load resources ONCE
# -------------------------------
print("[+] Loading embedding model...")
model = SentenceTransformer(MODEL_NAME)

print("[+] Loading FAISS index...")
index = faiss.read_index(str(INDEX_PATH))

print("[+] Loading text chunks...")
with open(TEXTS_PATH, "rb") as f:
    texts = pickle.load(f)

print("[✓] Retriever initialized successfully")


# -------------------------------
# Core Retrieval Function
# -------------------------------

def retrieve_context(query: str, top_k: int = TOP_K) -> str:
    """
    Given a user query, return relevant context
    from QuantixOne knowledge base.
    """
    # Convert query to embedding
    query_embedding = model.encode([query])
    query_embedding = np.array(query_embedding).astype("float32")

    # FAISS similarity search
    distances, indices = index.search(query_embedding, top_k)

    retrieved_chunks = []
    for idx in indices[0]:
        if idx < len(texts):
            retrieved_chunks.append(texts[idx])

    # Combine into single context
    context = "\n\n".join(retrieved_chunks)

    return context
