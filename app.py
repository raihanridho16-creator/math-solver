"""
MATH SOLVER – Linear Inequality & Absolute Value Calculator
Jalankan dengan:  streamlit run app.py
"""
import streamlit as st

from ui import styles, views

st.set_page_config(page_title="MATH SOLVER", page_icon="🧮", layout="wide",
                   initial_sidebar_state="expanded")

styles.inject()        # tema navy/putih/biru muda
views.init_state()     # nilai awal session_state
views.render_sidebar() # menu navigasi
views.render_page()    # halaman aktif
