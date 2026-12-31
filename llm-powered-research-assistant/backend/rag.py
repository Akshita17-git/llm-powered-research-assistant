import faiss
import numpy as np
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import EMBED_MODEL, CHUNK_SIZE, OVERLAP

def chunk(name, pages, size=CHUNK_SIZE, overlap=OVERLAP):
    splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap)
    return [{"doc": name, "page": p, "text": t} for p, text in pages for t in splitter.split_text(text)]

def load_embedder():
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(EMBED_MODEL)
    return lambda texts: model.encode(texts, normalize_embeddings=True)

class VectorStore:
    """Cosine similarity: inner product over normalised vectors."""
    def __init__(self, embed, chunks):
        self.embed, self.chunks = embed, chunks
        vectors = np.asarray(embed([c["text"] for c in chunks]), dtype="float32")
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def search(self, query, k=5):
        q = np.asarray(self.embed([query]), dtype="float32")
        scores, ids = self.index.search(q, min(k, len(self.chunks)))
        return [{**self.chunks[i], "score": float(s)} for s, i in zip(scores[0], ids[0]) if i >= 0]
