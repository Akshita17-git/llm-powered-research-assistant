import time
from . import prompts
from .llm_service import generate

def retrieval_metrics(results, expected_page):
    ranks = [i for i, r in enumerate(results, 1) if r["page"] == expected_page]
    return {"hit": int(bool(ranks)), "mrr": 1 / ranks[0] if ranks else 0.0,
            "precision_at_k": len(ranks) / max(len(results), 1),
            "mean_similarity": sum(r["score"] for r in results) / max(len(results), 1)}

def answer(store, question, k, chat=(), llm=generate):
    start = time.perf_counter()
    # Include the previous question so follow-ups retrieve the right passages.
    previous = [m["content"] for m in chat if m["role"] == "user"][-1:]
    hits = store.search(" ".join(previous + [question]), k)
    text = llm(f"History:\n{prompts.history(list(chat))}\n\nSources:\n"
               f"{prompts.context(hits, 20000)}\n\nQuestion: {question}")
    return text, hits, time.perf_counter() - start

def judge(question, reply, hits, llm=generate):
    return llm("Grade the answer against the sources. Return JSON with faithfulness, completeness, "
               "relevance (each 0 to 1) and reason.\n"
               f"Question: {question}\nAnswer: {reply}\n{prompts.context(hits, 20000)}", as_json=True)
