"""Tema visual EdTech: navy blue, putih, dan aksen biru muda."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

/* Font modern (selektor dibatasi agar ikon bawaan Streamlit tidak rusak) */
html, body, .stApp, .stMarkdown, p, label, h1, h2, h3, h4, input, textarea,
.stButton button, .stDownloadButton button { font-family: 'Poppins', sans-serif; }

.stApp { background: #F4F8FC; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1180px; }
h1, h2, h3, h4 { color: #0B2545; letter-spacing: -0.01em; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #0B2545 0%, #13315C 100%); }
[data-testid="stSidebar"] * { color: #E8F1FA; }
[data-testid="stSidebar"] div[role="radiogroup"] { gap: .25rem; }
[data-testid="stSidebar"] div[role="radiogroup"] label {
    padding: .55rem .8rem; border-radius: 12px; width: 100%; transition: background .15s;
}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background: rgba(143,208,240,.16); }
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: rgba(47,168,224,.28); box-shadow: inset 3px 0 0 #8FD0F0;
}
.brand { font-size: 1.35rem; font-weight: 700; color: #fff; margin-bottom: .1rem; }
.brand-sub { font-size: .78rem; color: #8FD0F0 !important; margin-bottom: 1.2rem; }

/* ---------- Hero ---------- */
.hero {
    background: linear-gradient(135deg, #0B2545 0%, #1D4E89 70%, #2FA8E0 140%);
    border-radius: 22px; padding: 2.4rem 2.2rem; color: #fff;
    box-shadow: 0 14px 34px rgba(11,37,69,.22); margin-bottom: 1.4rem;
}
.hero * { color: #fff; }
.hero-badge { display: inline-block; background: rgba(143,208,240,.22); border-radius: 999px;
    padding: .25rem .8rem; font-size: .78rem; margin-bottom: .8rem; }
.hero h1 { font-size: 2.8rem; margin: 0; font-weight: 700; color: #fff; }
.hero h3 { font-weight: 500; margin: .2rem 0 .8rem; color: #BFE6F8; font-size: 1.2rem; }
.hero p { max-width: 720px; margin: 0; opacity: .92; line-height: 1.65; }

/* ---------- Card & komponen ---------- */
.card {
    background: #fff; border-radius: 18px; padding: 1.3rem 1.4rem;
    box-shadow: 0 6px 22px rgba(11,37,69,.08); border: 1px solid #E3ECF5; height: 100%;
}
.card h4 { margin: 0 0 .4rem; }
.card p { color: #3B4F66; margin: 0; line-height: 1.6; font-size: .93rem; }
.card .icon { font-size: 1.8rem; margin-bottom: .4rem; }
.step-no { display: inline-flex; width: 30px; height: 30px; border-radius: 50%;
    background: #2FA8E0; color: #fff; align-items: center; justify-content: center;
    font-weight: 600; margin-bottom: .5rem; }
.page-title { font-size: 1.9rem; font-weight: 700; color: #0B2545; margin-bottom: .2rem; }
.page-sub { color: #4A5D73; margin-bottom: 1.2rem; }
.hp-card {
    background: linear-gradient(135deg, #E6F3FB, #fff); border: 1.5px solid #2FA8E0;
    border-radius: 18px; padding: 1.2rem 1.5rem; margin: .4rem 0 1rem;
    box-shadow: 0 6px 22px rgba(47,168,224,.18);
}
.hp-label { font-size: .85rem; color: #1D4E89; font-weight: 600; }
.hp-problem { color: #4A5D73; font-size: .95rem; margin-top: .15rem; }
.hp-value { font-size: 2rem; font-weight: 700; color: #0B2545; margin-top: .2rem; word-break: break-word; }

/* Container ber-border Streamlit -> card membulat */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #fff; border-radius: 18px !important; border: 1px solid #E3ECF5 !important;
    box-shadow: 0 6px 22px rgba(11,37,69,.07);
}
.stButton > button, .stDownloadButton > button {
    border-radius: 12px; font-weight: 600; padding: .55rem 1rem;
}
.stButton > button[kind="primary"] { background: #1D4E89; border: none; color: #fff; }
.stButton > button[kind="primary"]:hover { background: #0B2545; }
.stTextInput input { border-radius: 10px; }

/* ---------- Responsif ---------- */
@media (max-width: 768px) {
    .hero { padding: 1.6rem 1.2rem; }
    .hero h1 { font-size: 2rem; }
    .hp-value { font-size: 1.45rem; }
    .page-title { font-size: 1.5rem; }
    .block-container { padding-left: 1rem; padding-right: 1rem; }
}
</style>
"""


def inject() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
