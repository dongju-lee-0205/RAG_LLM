import os
import streamlit as st
# ==============================================




# ==============================================
# 
# ==============================================
def setup_environment():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    try:
        os.chdir(current_dir)
    except Exception as e:
        st.error(f"작업 디렉토리 변경 실패: {e}")
# ==============================================
