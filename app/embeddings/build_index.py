from pathlib import Path
from sentence_transformers import SentenceTransformer
import faiss
import pickle
from pypdf import PdfReader
import numpy as np

# -------------------------------
# Paths
# -------------------------------
PDF_PATH = Path("data/pdfs/QuantixOne_Knowledge_Base.pdf")
INDEX_DIR = Path("app/embeddings/faiss_index")
INDEX_DIR.mkdir(parents=True, exist_ok=True)

INDEX_PATH = INDEX_DIR / "quantixone.index"
TEXTS_PATH = INDEX_DIR / "texts.pkl"

# -------------------------------
# Config  ✅ MULTILINGUAL MODEL
# -------------------------------
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
CHUNK_SIZE = 500        # characters
CHUNK_OVERLAP = 100     # characters

# -------------------------------
# Helpers
# -------------------------------

def load_pdf_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    full_text = ""

    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text += text + "\n"

    return full_text


def chunk_text(text: str):
    chunks = []
    start = 0
    length = len(text)

    while start < length:
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()

        if len(chunk) > 100:
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


# -------------------------------
# Build Index
# -------------------------------

def main():
    print("[+] Loading PDF...")
    text = load_pdf_text(PDF_PATH)

    print("[+] Chunking text...")
    chunks = chunk_text(text)
    print(f"[✓] Total chunks: {len(chunks)}")

    print("[+] Loading MULTILINGUAL embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    print("[+] Generating embeddings...")
    embeddings = model.encode(
        chunks,
        show_progress_bar=True,
        convert_to_numpy=True
    ).astype("float32")

    print("[+] Building FAISS index...")
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    print("[+] Saving index and metadata...")
    faiss.write_index(index, str(INDEX_PATH))

    with open(TEXTS_PATH, "wb") as f:
        pickle.dump(chunks, f)

    print("[✓] FAISS index built successfully")
    print(f"Index saved at: {INDEX_PATH}")
    print(f"Texts saved at: {TEXTS_PATH}")


# -------------------------------
# Entry Point
# -------------------------------

if __name__ == "__main__":
    main()
