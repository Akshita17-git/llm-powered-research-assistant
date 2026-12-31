import fitz, numpy as np, pytest
from backend import rag, prompts, evaluator, llm_service
from backend.pdf_processor import extract, PDFError

def pdf(*pages):
    d = fitz.open()
    for t in pages:
        p = d.new_page()
        if t: p.insert_text((72, 72), t)
    return d.tobytes()

def fake_embed(texts):  # stands in for the real model
    v = np.array([[t.lower().count("cat"), t.lower().count("dog"), .01] for t in texts])
    return v / np.linalg.norm(v, axis=1, keepdims=True)

def store():
    return rag.VectorStore(fake_embed, rag.chunk("a.pdf", extract("a.pdf", pdf("dog dog", "cat cat"))))

def test_extract_keeps_pages():
    assert extract("a.pdf", pdf("one", "", "three")) == [(1, "one"), (3, "three")]

@pytest.mark.parametrize("name,data", [("a.txt", b"%PDF"), ("a.pdf", b"nope"), ("a.pdf", pdf("")), ("a.pdf", b"%PDF junk")])
def test_bad_files(name, data):
    with pytest.raises(PDFError):
        extract(name, data)

def test_retrieval_and_metrics():
    hits = store().search("cat", 2)
    assert hits[0]["page"] == 2 and evaluator.retrieval_metrics(hits, 2)["mrr"] == 1

def test_answer_sends_sources():
    seen = []
    evaluator.answer(store(), "cat?", 1, llm=lambda p: seen.append(p) or "ok")
    assert 'page="2"' in seen[0]

def test_context_limit():
    assert prompts.context([{"doc": "a", "page": 1, "text": "x" * 100}], 10) == ""

def test_missing_key(monkeypatch):
    monkeypatch.setattr(llm_service, "API_KEY", "")
    with pytest.raises(llm_service.LLMError):
        llm_service.generate("hi")
