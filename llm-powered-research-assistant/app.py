import pandas as pd
import streamlit as st
import config
from backend import prompts, rag, evaluator
from backend.llm_service import generate, LLMError
from backend.pdf_processor import extract, PDFError
from frontend.style import header, card

st.set_page_config("Research Assistant", "📑", layout="wide")
header()
S = st.session_state
S.setdefault("docs", {}); S.setdefault("chat", []); S.setdefault("key", 0)
embedder = st.cache_resource(show_spinner="Loading embedding model")(rag.load_embedder)

with st.sidebar:
    page = st.radio("Go to", ["Library", "Ask", "Summarise", "Compare", "Research tools", "Evaluate"])
    size = st.slider("Chunk size", 300, 2000, config.CHUNK_SIZE, 100)
    overlap = st.slider("Chunk overlap", 0, 250, config.OVERLAP, 25)
    k = st.slider("Passages retrieved", 2, 10, config.TOP_K)
    st.caption(f"Model: {config.MODEL}. Switch light or dark in the ⋮ menu, under Settings.")

def get_store(names):
    key = (tuple(names), size, overlap)
    if S.get("store_key") != key:
        chunks = [c for n in names for c in rag.chunk(n, S.docs[n], size, overlap)]
        with st.spinner(f"Indexing {len(chunks)} passages"):
            S.store, S.store_key = rag.VectorStore(embedder(), chunks), key
    return S.store

def paper_text(names):
    share = config.MAX_CONTEXT // len(names)
    return "\n".join(prompts.spread(rag.chunk(n, S.docs[n], 1500, 0), share) for n in names)

def library():
    files = st.file_uploader("Drop research papers here", type="pdf", accept_multiple_files=True, key=f"up{S.key}")
    if files and st.button("Add to library", type="primary"):
        bar = st.progress(0.0)
        for i, f in enumerate(files, 1):
            try:
                S.docs[f.name] = extract(f.name, f.getvalue()); S.pop("store_key", None)
                st.success(f"Added {f.name}")
            except PDFError as e:
                st.error(str(e))
            bar.progress(i / len(files))
    for name, pages in list(S.docs.items()):
        card(name, f"{len(pages)} pages with text, {sum(len(t.split()) for _, t in pages):,} words")
        if st.button("Remove", key=name):
            del S.docs[name]; S.chat = []; S.key += 1; S.pop("store_key", None); st.rerun()

def ask(names):
    if st.button("Clear chat"): S.chat = []
    for m in S.chat:
        st.chat_message(m["role"]).write(m["content"])
    if q := st.chat_input("Ask about your papers", max_chars=2000):
        st.chat_message("user").write(q)
        with st.spinner("Reading the relevant passages"):
            reply, hits, secs = evaluator.answer(get_store(names), q, k, S.chat)
        st.chat_message("assistant").write(reply)
        with st.expander(f"Retrieved passages ({secs:.1f}s)"):
            for h in hits:
                card(f'{h["doc"]}, page {h["page"]} (similarity {h["score"]:.2f})', h["text"])
        S.chat += [{"role": "user", "content": q}, {"role": "assistant", "content": reply}]

def summarise(names):
    name = st.selectbox("Paper", names)
    if st.button("Summarise paper", type="primary"):
        with st.spinner("Summarising"):
            result = generate(f"{prompts.SUMMARY}\n{paper_text([name])}", as_json=True)
        for title, items in result.items():
            with st.expander(title.replace("_", " ").capitalize(), expanded=True):
                for item in items if isinstance(items, list) else [items]:
                    st.markdown(f"- {item}")

def compare(names):
    chosen = st.multiselect("Papers to compare", names, names[:3], max_selections=5)
    if len(chosen) < 2:
        st.info("Choose at least two papers."); return
    if st.button("Compare papers", type="primary"):
        with st.spinner("Comparing"):
            result = generate(f"{prompts.COMPARE}\n{paper_text(chosen)}", as_json=True)
        table = pd.DataFrame(result.get("rows", []))
        st.table(table)
        st.download_button("Download CSV", table.to_csv(index=False), "comparison.csv")

def tools(names):
    tool = st.selectbox("Tool", list(prompts.TOOLS))
    if st.button("Generate", type="primary"):
        with st.spinner("Working"):
            out = generate(f"{prompts.TOOLS[tool]}\n{paper_text(names)}")
        st.markdown(out)
        st.download_button("Download", out, "notes.md")

def evaluate(names):
    q = st.text_input("Test question")
    expected = st.number_input("Page that contains the answer", 1, step=1)
    target = st.selectbox("In paper", names)
    if st.button("Run evaluation", type="primary") and q.strip():
        with st.spinner("Evaluating"):
            store = get_store(names)
            reply, hits, secs = evaluator.answer(store, q, k)
            metrics = evaluator.retrieval_metrics(
                [{**h, "page": h["page"] if h["doc"] == target else None} for h in hits], expected)
            grade = evaluator.judge(q, reply, hits)
        st.write(reply)
        scores = {**metrics, **{x: grade.get(x) for x in ("faithfulness", "completeness", "relevance")}}
        st.bar_chart(pd.Series(scores, dtype=float))
        st.caption(f'Latency {secs:.2f}s. Judge: {grade.get("reason", "")}')

if page == "Library":
    library()
elif not S.docs:
    st.info("Add a PDF in Library first.")
else:
    try:
        {"Ask": ask, "Summarise": summarise, "Compare": compare,
         "Research tools": tools, "Evaluate": evaluate}[page](list(S.docs))
    except LLMError as e:
        st.error(str(e))
    except Exception:
        st.error("Something went wrong. Check that the embedding model could be downloaded, then retry.")
