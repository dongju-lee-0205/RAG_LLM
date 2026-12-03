import streamlit as st
from chroma.config.constants import (
    STATUS_DISPLAY_MAP, STATUS_PENDING, STATUS_RESOLVED, SESSION_TARGET_LOG_ID,
    SESSION_CURRENT_TAB, SESSION_TARGET_QUESTION, TAB_CONTEXT, STATUS_BADGE
)
from chroma.components.trend_render import render_weekly_trend
from chroma.components.filter_render import render_filter_form
from chroma.components.metric_render import render_metric_cards
from chroma.components.log_render import render_log_table_header, render_log_section, render_log_details
from chroma.components.pagination_render import render_pagination
from chroma.service.fallback_service import (
    get_formatted_fallback_data, 
    change_fallback_status, 
    get_fallback_metrics_data, 
    get_fallback_trend_data, 
    get_fallback_total_pages
)
# ==============================================




# ==============================================
# 1. 데이터 캐싱
# ==============================================
@st.cache_data(ttl=100)
def get_cached_fallback_data(page=1, page_size=20):
    return get_formatted_fallback_data(page, page_size)

@st.cache_data(ttl=100)
def get_cached_trend_data():
    return get_fallback_trend_data()

@st.cache_data(ttl=100)
def get_cached_total_pages(page_size):
    return get_fallback_total_pages(page_size=page_size)

@st.cache_data(ttl=100)
def get_cached_metrics_data():
    return get_fallback_metrics_data()
# ==============================================




# ==============================================
# 2. 상태 변경 및 문서 추가 기능
# ==============================================
def handle_status_change(log_id, new_status):
    change_fallback_status(log_id, new_status)
    st.cache_data.clear()
    st.rerun()
        
def handle_add_document(log_id, question):
    st.session_state[SESSION_TARGET_LOG_ID] = log_id
    st.session_state[SESSION_TARGET_QUESTION] = question
    st.session_state[SESSION_CURRENT_TAB] = TAB_CONTEXT
    st.cache_data.clear()
    st.rerun()
# ==============================================




# ==============================================
# 3. Fallback 탭 뷰 렌더링
# ==============================================
def fallback_view_tab():    
    if not st.session_state.initialized:
        st.warning("[DB 연결]을 먼저 진행해주세요.")
        return
    
    if "fallback_page" not in st.session_state:
        st.session_state.fallback_page = 1
        
    trend_df = get_cached_trend_data()
    total_pages = get_cached_total_pages(page_size=20)
    df_display = get_cached_fallback_data(page=st.session_state.fallback_page, page_size=20)
    total_fallbacks, today_fallbacks, resolve_rate = get_cached_metrics_data()
    
    render_metric_cards([
        {"label": "총 Fallback",  "value": f"{total_fallbacks:,}",  "unit": "건"},
        {"label": "오늘 Fallback","value": f"{today_fallbacks:,}",  "unit": "건"},
        {"label": "대응 완료율",  "value": f"{resolve_rate:.1f}",   "unit": "%"},
    ])
    st.write("")
    
    render_weekly_trend(trend_df, title="Fallback Trend")
    st.write("")
    
    #keyword, status, date, sort_by, sort_order, btn_reset, btn_search = render_filter_form(
    #    form_key="fallback_filter_form",
    #    status_options=["전체 상태", "🔴 Pending", "🟢 Resolved", "⚪ Ignored"]
    #)
    
    st.write("") 
    render_log_table_header()
    
    def expand_fallback(row):
        render_log_details(row, is_fallback_page=True, on_status_change=handle_status_change, on_add_document=handle_add_document)
    
    render_log_section(df_display, section_key="fallback_log_section", badge_map=STATUS_BADGE, on_expand=expand_fallback)
    
    st.write("")
    render_pagination(session_key="fallback_page", total_pages=total_pages)
# ==============================================


