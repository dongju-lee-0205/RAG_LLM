import streamlit as st
from chroma.service.api_client import call_add_document_api
from chroma.service.fallback_service import change_fallback_status
from chroma.components.context_render import force_scroll_to_top
from chroma.config.constants import TAB_FALLBACK, TAB_CONTEXT, SESSION_CURRENT_TAB, SESSION_TARGET_QUESTION, SESSION_TARGET_LOG_ID, STATUS_RESOLVED
# ==============================================




# ==============================================
# 
# ==============================================
st.markdown("""
<style>
.rag-form .stTextArea textarea { height: 100px !important; }
.rag-form { max-width: 900px; }
</style>
""", unsafe_allow_html=True)
# ==============================================




# ==============================================
# 
# ==============================================
def _go_to_fallback_page():
    st.session_state[SESSION_CURRENT_TAB] = TAB_FALLBACK
    
    if SESSION_TARGET_QUESTION in st.session_state:
        del st.session_state[SESSION_TARGET_QUESTION]

    if SESSION_TARGET_LOG_ID in st.session_state:
        del st.session_state[SESSION_TARGET_LOG_ID]
    
    st.rerun()
# ==============================================




# ==============================================
# 
# ==============================================
def context_view_tab():
    force_scroll_to_top()
    default_q = st.session_state.get(SESSION_TARGET_QUESTION, "")
    st.markdown('<div class="rag-form">', unsafe_allow_html=True)
    
    with st.container(key="rag_form_container"):
        with st.form("knowledge_add_form"):
            st.subheader("1. 답변 컨텐츠")
            question = st.text_input("사용자 질문 *", value=default_q, placeholder="영업시간 알려주세요")
            content = st.text_area("챗봇 답변 *", height=150, placeholder="실제 챗봇의 대답으로 쓸 텍스트를 입력하세요...")
            
            st.subheader("2. 카테고리")
            
            c0, c1, c2, c3 = st.columns(4)
            with c0: level0 = st.text_input("Level 0 *", placeholder="...")
            with c1: level1 = st.text_input("Level 1", placeholder="...")
            with c2: level2 = st.text_input("Level 2", placeholder="...")
            with c3: level3 = st.text_input("Level 3")
            
            st.subheader("3. 기타 정보")
            url = st.text_input("출처 URL", placeholder="https://www...")
            st.write("")
            
            _, submit_button, cancel_button = st.columns([3, 1, 1])
            with submit_button:
                submitted = st.form_submit_button("Push", use_container_width=True)
            with cancel_button:
                cancelled = st.form_submit_button("Cancel", use_container_width=True)
            
            if cancelled:
                st.session_state["_register_msg"] = "등록이 취소되었습니다."
                _go_to_fallback_page()
            
            if submitted:
                if not content or not question or not level0:
                    st.error("질문, 답변, Level 0은 필수입니다.")
                else:
                    payload = {
                        "content": content,
                        "content_example_question": question,
                        "level0": level0,
                        "level1": level1,
                        "level2": level2,
                        "level3": level3,
                        "url": url,
                        "status": False
                    }
                    is_success, msg = call_add_document_api(payload)
                    
                    if is_success:
                        if SESSION_TARGET_LOG_ID in st.session_state:
                            target_log_id = st.session_state[SESSION_TARGET_LOG_ID]
                            change_fallback_status(target_log_id, STATUS_RESOLVED)
                        st.session_state["_register_msg"] = "등록이 완료됐습니다."
                        _go_to_fallback_page()
                    else:
                        st.error("등록 실패: " + msg)
        st.markdown('</div>', unsafe_allow_html=True)
# ==============================================

