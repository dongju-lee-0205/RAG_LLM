import streamlit as st
from chroma.components.metric_render import render_metric_cards
from chroma.components.latency_render import render_stacked_latency_chart, show_latency_detail_dialog
from chroma.service.latency_service import get_latency_metrics_data, get_latency_log_data
# ==============================================




# ==============================================
# 1. 데이터 캐싱
# ==============================================
@st.cache_data(ttl=100)
def get_cached_latency_metrics():
    return get_latency_metrics_data()

@st.cache_data(ttl=100)
def get_cached_latency_logs():
    return get_latency_log_data(limit=60)
# ==============================================




# ==============================================
# 2. Latency 탭 뷰 렌더링
# ==============================================
def latency_view_tab():
    if not st.session_state.initialized:
        st.warning("[DB 연결]을 먼저 진행해주세요.")
        return

    avg_lat, p95_lat, over_rate  = get_cached_latency_metrics()
    render_metric_cards([
        {"label": "평균 지연시간",  "value": f"{avg_lat:.2f}",  "unit": "초"},
        {"label": "상위 5% 지연",   "value": f"{p95_lat:.2f}",  "unit": "초"},
        {"label": "5초 초과 비율",  "value": f"{over_rate:.1f}","unit": "%"}
    ])
    st.write("")

    df = get_cached_latency_logs()
    if df.empty:
        st.info("현재 분석할 Latency 데이터가 없습니다.")
        return
    
    event = render_stacked_latency_chart(df)

    if event and len(event.selection.bar_click) > 0:
        clicked_id = event.selection.bar_click[0]["id"]
        clicked_row = df[df['id'] == clicked_id].iloc[0]
        show_latency_detail_dialog(clicked_row)
# ==============================================