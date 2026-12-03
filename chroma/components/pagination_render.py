import streamlit as st
# ==============================================




# ==============================================
# 페이지네이션 컴포넌트
# ==============================================
def render_pagination(session_key: str, total_pages: int):
    current = st.session_state.get(session_key, 1)
    container_key = f"{session_key}_pagination_container" # CSS: [class$="pagination_container"]

    if total_pages <= 7:
        page_items = list(range(1, total_pages + 1))
    elif current <= 3:
        page_items = [1, 2, 3, 4, '...', total_pages]
    elif current >= total_pages - 2:
        page_items = [1, '...', total_pages - 3, total_pages - 2, total_pages - 1, total_pages]
    else:
        page_items = [1, '...', current - 1, current, current + 1, '...', total_pages]

    with st.container(key=container_key):
        cols = st.columns([17] + [1.3] * len(page_items) + [17], vertical_alignment="center")
        for idx, item in enumerate(page_items):
            with cols[idx + 1]:
                if item == '...':
                    st.markdown("<div style='text-align:center;color:gray;'>...</div>", unsafe_allow_html=True)
                else:
                    btn_type = "primary" if current == item else "secondary"
                    if st.button(str(item), key=f"{session_key}_btn_{item}", type=btn_type, use_container_width=True):
                        st.session_state[session_key] = item
                        st.rerun()
# ==============================================

