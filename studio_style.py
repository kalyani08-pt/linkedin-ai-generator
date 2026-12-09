"""Static visual identity for the Studio. Never interpolate user text into HTML."""
import streamlit as st

CSS = """
<style>
.stApp {background: radial-gradient(ellipse at 95% 0%, #e0edff 0%, transparent 38%), #f7f9fc;}
[data-testid="stSidebar"] {background: #edf3fa; border-right: 1px solid #d8e3ef;}
[data-testid="stMainBlockContainer"] {max-width: 1440px; padding-top: 2rem; padding-bottom: 4rem;}
.studio-brand {font-size: 1.35rem; font-weight: 800; letter-spacing: -.04em; color: #142e49; margin-bottom: .3rem;}
.studio-brand span {color: #0a66c2; background:linear-gradient(100deg,#0a66c2,#5962ce,#a23e87); -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent;}
.studio-eyebrow {font-size: .72rem; font-weight: 750; letter-spacing: .15em; text-transform: uppercase; color: #0a66c2;}
.studio-hero {position:relative; overflow:hidden; border-radius: 24px; padding: clamp(22px, 3vw, 40px); margin-bottom: 1.3rem; background: linear-gradient(115deg,#123c72 0%,#0a66c2 46%,#465fc5 76%,#8958bd 100%); color: #fff; box-shadow: 0 12px 28px #123c7220;}
.studio-hero:before {content:""; position:absolute; inset:auto 0 0; height:4px; background:linear-gradient(90deg,#0a66c2,#4285f4,#8b67d5,#d96593,#f2b36b);}
.studio-hero:after {content:""; position:absolute; width: 250px; height:250px; border: 1px solid #ffffff32; border-radius:50%; right:-30px; top:-90px; box-shadow:0 0 0 34px #ffffff0c,0 0 0 68px #ffffff09; pointer-events:none;}
.studio-hero h1 {position:relative; z-index:1; font-size:clamp(1.75rem,3vw,2.75rem); line-height:1.08; color:#fff; letter-spacing:-.045em; margin:.6rem 0;}
.studio-hero p {position:relative; z-index:1; color:#e7f0ff; max-width:650px; font-size:.95rem; margin:.7rem 0 0;}
.studio-hero .studio-eyebrow {color:#d9eaff;}
.studio-steps {display:flex; flex-wrap:wrap; gap:8px; margin:0 0 1.2rem;}
.studio-step {border:1px solid #d8e4f1; background:#fff; color:#305274; padding:7px 13px; border-radius:999px; font-size:.78rem; font-weight:650;}
.studio-empty {border:1px dashed #c3d7ef; background:linear-gradient(145deg,#fff,#eaf2ff); border-radius:20px; padding:clamp(24px,4vw,46px); text-align:center; color:#305274;}
.studio-empty strong {display:block; font-size:1.2rem; color:#142e49; margin:.8rem 0;}
.studio-orb {box-shadow:0 6px 18px #0a66c21a; display:grid; place-items:center; margin:auto; width:60px; height:60px; border-radius:20px; background:linear-gradient(135deg,#d6eaff,#e7e0ff 60%,#fce1ee); color:#0a66c2; font-size:30px;}
[data-testid="stForm"] {background:#fff; border:1px solid #dce6f0; border-radius:18px; padding:1.15rem; box-shadow:0 6px 18px #123c7209;}
[data-testid="stMetric"] {border:1px solid #dce6f0; border-radius:14px; background:#fff; padding:.85rem; min-height:100px;}
[data-testid="stMetricValue"] {font-weight:750; letter-spacing:-.04em; font-size:clamp(1.1rem,2vw,1.8rem);}
[data-testid="stExpander"] {background:#fff; border-radius:14px;}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {border-radius:11px; font-weight:650; transition: box-shadow .15s ease;}
.stButton button:hover, .stDownloadButton button:hover, .stFormSubmitButton button:hover {box-shadow:0 4px 14px #0a66c220;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:8px 10px; border-radius:10px; margin:3px 0;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#dbeaff;}
@media(max-width:640px) {.studio-hero {border-radius:16px;} [data-testid="stMainBlockContainer"] {padding-left:1rem;padding-right:1rem;} .studio-hero:after{opacity:.45;}}
@media(prefers-reduced-motion:reduce) { .stButton button,.stDownloadButton button,.stFormSubmitButton button {transition:none;} }
</style>
"""
def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)

def brand():
    st.markdown('<div class="studio-brand">✳ LinkedIn <span>AI Studio</span></div>', unsafe_allow_html=True)

def hero(page):
    # All markup and text below are trusted, static application copy.
    copy = {
        "Generate": ("01 / CREATE", "Make your next post matter.", "Turn a thought into a polished professional draft, then see how the language performs."),
        "Refine": ("02 / REFINE", "Good ideas. Better words.", "Explore new versions, compare meaning and make every sentence your own."),
        "Library": ("03 / ORGANIZE", "Your ideas, all in one place.", "Find, revisit and organize your drafts and favorite versions.")
    }
    eyebrow, title, description = copy[page]
    st.markdown(f'<div class="studio-hero"><div class="studio-eyebrow">{eyebrow} · AI WRITING WORKSPACE</div><h1>{title}</h1><p>{description}</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="studio-steps"><span class="studio-step">✦ Create</span><span class="studio-step">◉ Analyze</span><span class="studio-step">↗ Refine</span><span class="studio-step">▤ Organize</span></div>', unsafe_allow_html=True)

def empty_preview():
    st.markdown('<div class="studio-empty"><div class="studio-orb">✦</div><strong>Great posts start with an idea.</strong>Enter a topic and generate a draft. Your text, sentiment and readability insights will appear here.</div>', unsafe_allow_html=True)
