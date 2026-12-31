import html
import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@600&family=Figtree:wght@400;600&display=swap');
.stApp p,.stApp label,.stApp button,.stApp input{font-family:Figtree,sans-serif}
h1,h2,h3{font-family:Fraunces,serif!important}
.hero{padding:2.4rem 2rem;border-radius:6px 28px 6px 28px;color:#fff;margin-bottom:1.2rem;
 background:linear-gradient(120deg,#1e1b4b,#4338ca,#0f766e,#1e1b4b);background-size:300% 300%;animation:flow 14s ease infinite}
.hero h1{color:#fff;margin:0;font-size:clamp(1.8rem,4vw,3rem)}
.hero span{background:linear-gradient(#fde047aa,#fde047aa) no-repeat 0 85%/0 35%;animation:mark 1.4s .4s forwards}
.card{border:1px solid #8884;border-left:6px solid #facc15;border-radius:4px 14px 14px 4px;padding:.8rem 1rem;margin:.5rem 0;transition:transform .2s}
.card:hover{transform:translateX(6px)}
[data-testid="stChatMessage"]{animation:rise .35s ease}
@keyframes flow{50%{background-position:100% 50%}}
@keyframes mark{to{background-size:100% 35%}}
@keyframes rise{from{opacity:0;transform:translateY(10px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.hero span{background-size:100% 35%}}
</style>"""

def header():
    st.markdown(CSS + '<div class="hero"><h1><span>Read papers. Ask them anything.</span></h1>'
                '<p>Answers grounded in your PDFs, with page references.</p></div>', unsafe_allow_html=True)

def card(title, detail):
    st.markdown(f'<div class="card"><b>{html.escape(title)}</b><br>{html.escape(detail)}</div>',
                unsafe_allow_html=True)
