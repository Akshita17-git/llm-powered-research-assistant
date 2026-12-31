# LLM-Powered Research Assistant
Reading several papers is slow. Upload PDFs, then ask questions, summarise, compare and take notes, with answers grounded in the documents.

## Features
Multi-PDF upload and validation, cited chat, structured summaries, comparison table, research tools, retrieval and answer evaluation.

## Architecture
`PDF -> PyMuPDF -> clean -> LangChain splitter -> MiniLM embeddings -> FAISS -> context builder -> Gemini`
`app.py` UI, `backend/` logic, `frontend/` styling, `tests/`.

## LLM concepts
- **RAG:** only the passages closest to the question are sent to the model.
- **Embeddings:** normalised vectors, so inner product equals cosine similarity.
- **Grounding:** system prompt requires citations and a fixed "not found" reply.
- **Context engineering:** character budgets, short history, even sampling of long papers (not every passage is read).
- **Structured output:** JSON for summaries, comparison and judging.
- **Injection defence:** source text is declared untrusted.

## Setup (Python 3.10+)
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env                                # Windows: copy
Create a key at https://aistudio.google.com/apikey and set `GEMINI_API_KEY` in `.env`. Then:

    streamlit run app.py
The first indexing downloads the embedding model.

## Testing
    python -m pytest
Tests use a stand-in embedder and do not call Gemini.

## Evaluation
Hit rate, MRR, precision@k against a page you label; faithfulness, completeness and relevance graded by Gemini (indicative only, since a model grades a model); latency. No benchmark scores are claimed.

## Screenshots
Add after first run.

## Limitations and next steps
No OCR, in-memory storage only, no reranker.
