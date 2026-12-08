import streamlit as st
# ==============================================




# ==============================================
# 검색/필터 폼 컴포넌트
# ==============================================
def render_filter_form(form_key: str, status_options: list, title: str = "🔍 검색 및 필터"):
    with st.form(key=form_key, border=True):
        st.markdown(
            f"<div style='font-size:14px;font-weight:600;color:#1e293b;margin-bottom:5px;'>{title}</div>",
            unsafe_allow_html=True
        )
        cols = st.columns([1, 1, 1, 1, 1, 1, 1], vertical_alignment="center")
        with cols[0]: keyword    = st.text_input("질문 검색", placeholder="검색어 입력", label_visibility="collapsed")
        with cols[1]: status     = st.selectbox("상태", status_options, label_visibility="collapsed")
        with cols[2]: date       = st.date_input("기간", value=[], key=f"{form_key}_date", label_visibility="collapsed")
        with cols[3]: sort_by    = st.selectbox("정렬 기준", ["일시(Timestamp)", "지연시간(Latency)"], label_visibility="collapsed")
        with cols[4]: sort_order = st.selectbox("정렬 방식", ["내림차순(DESC)", "오름차순(ASC)"], label_visibility="collapsed")
        with cols[5]: btn_reset  = st.form_submit_button("초기화", use_container_width=True)
        with cols[6]: btn_search = st.form_submit_button("검색", type="primary", use_container_width=True)

    return keyword, status, date, sort_by, sort_order, btn_reset, btn_search
# ==============================================
