import streamlit as st
from chroma.config.constants import STATUS_SUCCESS, STATUS_FALLBACK, OVERVIEW_BADGE
from chroma.components.trend_render import render_weekly_trend
from chroma.components.log_render import render_log_table_header, render_log_section, render_log_details
from chroma.components.pagination_render import render_pagination
from chroma.components.filter_render import render_filter_form
from chroma.components.metric_render import render_metric_cards
from chroma.service.overview_service import (
    get_formatted_overview_data, 
    get_overview_metrics_data, 
    get_overview_trend_data, 
    get_overview_total_pages
)
# ==============================================




# ==============================================
# 1. 데이터 캐싱
# ==============================================
@st.cache_data(ttl=100)
def get_cached_trend_data():
    return get_overview_trend_data()

@st.cache_data(ttl=100)
def get_cached_total_pages(page_size):
    return get_overview_total_pages(page_size=page_size)

@st.cache_data(ttl=100)
def get_cached_overview_data(page, page_size):
    return get_formatted_overview_data(page=page, page_size=page_size)

@st.cache_data(ttl=100)
def get_cached_metrics_data():
    return get_overview_metrics_data()
# ==============================================




# ==============================================
# 2. Overview 탭 뷰 렌더링
# ==============================================
def overview_view_tab():    
    if not st.session_state.initialized:
        st.warning("[DB 연결]을 먼저 진행해주세요.")
        return
    
    if "overview_page" not in st.session_state:
        st.session_state.overview_page = 1
    
    trend_df = get_cached_trend_data()
    total_pages = get_cached_total_pages(page_size=20)
    df_display = get_cached_overview_data(page=st.session_state.overview_page, page_size=20)
    total_logs, today_count, success_rate = get_cached_metrics_data()
    
    render_metric_cards([
        {"label": "총 누적 질문", "value": f"{total_logs:,}",       "unit": "건"},
        {"label": "오늘 질문",    "value": f"{today_count:,}",      "unit": "건"},
        {"label": "정상 답변율",  "value": f"{success_rate:.1f}",   "unit": "%"},
    ])
    st.write("")
    
    render_weekly_trend(trend_df, title="Activity Trend")
    st.write("")
    
    #keyword, status, date, sort_by, sort_order, btn_reset, btn_search = render_filter_form(
    #    form_key="overview_filter_form",
    #    status_options=["전체 상태", "🟢 답변 완료", "🔴 답변 실패"],
    #    title="🔍 전체 대화 검색"
    #)
            
    st.write("") 
    render_log_table_header()
    
    def expand_overview(row):
        render_log_details(row, is_fallback_page=False)
        
    render_log_section(df_display, section_key="overview_log_section", badge_map=OVERVIEW_BADGE, on_expand=expand_overview)

    st.write("")
    render_pagination(session_key="overview_page", total_pages=total_pages)
# ==============================================



