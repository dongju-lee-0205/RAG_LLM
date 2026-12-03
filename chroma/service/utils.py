from pathlib import Path
import streamlit as st
# ==============================================




# ==============================================
# 1. log 관리 유틸
# ==============================================
def clear_logs():
    st.session_state.log_messages = []

def add_log(message):
    st.session_state.log_messages.append(message)
# ==============================================




# ==============================================
# 2. CSS 로드 유틸
# ==============================================
def load_css():
    css_path = Path(__file__).resolve().parent.parent / "style.css"
    st.markdown(f"<style>\n{css_path.read_text(encoding='utf-8')}\n</style>", unsafe_allow_html=True)
# ==============================================