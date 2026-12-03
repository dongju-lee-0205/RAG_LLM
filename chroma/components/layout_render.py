import streamlit as st
from chroma.service.app_init import initialize_app, disconnect_app
from chroma.service.utils import clear_logs
from chroma.config.constants import TAB_OVERVIEW, TAB_FALLBACK, TAB_CONTEXT, TAB_CATEGORY, SESSION_CURRENT_TAB, MENU_LABELS
# ==============================================




# ==============================================
# 1. 사이드바 상단 컴포넌트
# ==============================================
def _render_sidebar_header():
    st.markdown("""
    <div class="sidebar-header">
        <span class="sidebar-header-title">Admin Console</span>
    </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.get("initialized", False):
        if st.button("DB 연결", type="primary"):
            clear_logs()
            initialize_app()
            st.rerun()
    else:
        if st.button("DB 연결 해제"):
            clear_logs()
            disconnect_app()
            st.rerun()
# ==============================================




# ==============================================
# 2. 사이드바 메뉴 컴포넌트
# ==============================================
def _render_sidebar_menu(authenticator):
    authenticator.logout("로그아웃", "sidebar")
    
    st.markdown("<div class='sidebar-menu-title'>관리 메뉴</div>", unsafe_allow_html=True)

    current_tab = st.session_state.get(SESSION_CURRENT_TAB, TAB_OVERVIEW)
    
    for key, label in MENU_LABELS.items():
        btn_type = "primary" if current_tab == key else "secondary"
        
        if st.button(label, key=f"nav_{key}", use_container_width=True, type=btn_type):
            st.session_state[SESSION_CURRENT_TAB] = key
            st.rerun()
# ==============================================




# ==============================================
# 3. 사이드바 하단 컴포넌트
# ==============================================
def _render_sidebar_status():
    if st.session_state.get("initialized", False):
        chroma_color = "#22c55e" if st.session_state.get("collection") else "#94a3b8"
        chroma_text  = "Connected" if st.session_state.get("collection") else "Disconnected"
        pg_color     = "#22c55e" if st.session_state.get("conn") else "#94a3b8"
        pg_text      = "Connected" if st.session_state.get("conn") else "Disconnected"
    else:
        chroma_color = pg_color = "#94a3b8"
        chroma_text  = pg_text  = "Disconnected"
        
    st.markdown(f"""
    <div class="sidebar-status-box">
        <div class="status-row">
            <span>ChromaDB</span>
            <span class="status-indicator" style="color:{chroma_color};">● {chroma_text}</span>
        </div>
        <div class="status-row">
            <span>PostgreSQL</span>
            <span class="status-indicator" style="color:{pg_color};">● {pg_text}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
# ==============================================




# ==============================================
# 4. 메인 사이드바 조립 함수 (외부 호출)
# ==============================================
def render_sidebar(authenticator):
    with st.sidebar:
        _render_sidebar_header()
        _render_sidebar_menu(authenticator)
        _render_sidebar_status()
# ==============================================




# ==============================================
# 5. 페이지 상단 컴포넌트
# ==============================================
def render_header():
    current_label = MENU_LABELS.get(st.session_state.get(SESSION_CURRENT_TAB, TAB_OVERVIEW), "종합 대시보드")
    
    st.markdown(f"""
    <div style="position: fixed; top: 0; left: 16rem; right: 0; z-index: 200; background: white; border-bottom: 1px solid #e2e8f0; box-shadow: 0 1px 3px rgba(0,0,0,0.06); padding: 14px 2rem; display: flex; align-items: center; justify-content: space-between;">
        <span style="font-size:16px; font-weight:600; color:#1e293b;">{current_label}</span>
    </div>
    """, unsafe_allow_html=True)
# ==============================================




# ==============================================
# 6. 페이지 하단 컴포넌트
# ==============================================
def render_footer():
    st.divider()
    st.caption("© 2026 관리자 대시보드")
# ==============================================


