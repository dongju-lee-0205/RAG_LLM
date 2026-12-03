import streamlit as st
import pandas as pd
import altair as alt
from chroma.components.log_render import render_log_details
from chroma.config.constants import LATENCY_STAGE_NAMES
# ==============================================




# ==============================================
# 1. 차트 클릭 시 띄울 상세 로그 팝업
# ==============================================
@st.dialog(" ", width="large")
def show_latency_detail_dialog(row):
    st.html("<span class='latency-dialog'></span>")
    
    st.markdown(
        """
        <style>
        div[data-testid="stDialog"] div[role="dialog"]:has(.latency-dialog) {
            width: 55vw;
            max-height: 80vh;
            overflow-y: auto;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    row_dict = row.to_dict()
    
    if 'status' not in row_dict:
        row_dict['status'] = "SUCCESS" 
    
    render_log_details(row_dict, is_fallback_page=False)
# ==============================================




# ==============================================
# 2. 막대 차트
# ==============================================
def render_stacked_latency_chart(df: pd.DataFrame):
    if df.empty:
        return None
        
    melted_df = df.melt(
        id_vars=['id', 'timestamp', 'total_latency'], 
        value_vars=['latency_refine', 'latency_category', 'latency_retrieval', 'latency_generation'],
        var_name='stage', 
        value_name='latency'
    )
    
    melted_df['stage_label'] = melted_df['stage'].map(LATENCY_STAGE_NAMES)
    melted_df['stage_info'] = melted_df.apply(
            lambda row: f"{row['stage_label']} ({row['latency']:.2f}s)" if pd.notnull(row['latency']) else f"{row['stage_label']} (0.00s)", 
            axis=1
    )
    melted_df['total_latency_str'] = melted_df['total_latency'].apply(lambda x: f"{x:.2f}s" if pd.notnull(x) else "0.00s")
    
    selection = alt.selection_point(name="bar_click", fields=['id'], on='click', empty=False)

    chart = alt.Chart(melted_df).mark_bar(
        size=14,
        cornerRadiusTopLeft=4,
        cornerRadiusTopRight=4,
        stroke='#FFFFFF',
        strokeWidth=1
    ).encode(
        x=alt.X('id:O', axis=alt.Axis(title=None, labels=True, ticks=False, labelAngle=-45, labelAlign='right', labelBaseline='middle')),
        y=alt.Y('latency:Q', axis=alt.Axis(title=None), stack='zero'),
        color=alt.Color(
            'stage_label:N', 
            scale=alt.Scale(
                domain=['1. Refine', '2. Category', '3. Retrieval', '4. Generation'],
                range=['#CBD5E1', '#94A3B8', '#475569', '#1E293B']
            ),
            legend=None
        ),
        order=alt.Order('stage_label:N', sort='ascending'),
        opacity=alt.condition(selection, alt.value(1), alt.value(0.8)),
        tooltip=[
            alt.Tooltip('timestamp:T', title='날짜', format='%Y-%m-%d'),
            alt.Tooltip('stage_info:N', title='진행 단계'),
            alt.Tooltip('total_latency_str:N', title='총 소요시간')
        ]
    ).add_params(selection)

    final_chart = chart.properties(height=280).configure(background="#ffffff").configure_view(strokeWidth=0)
    with st.container(key="chart_block"):
        custom_title_and_legend = """
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 30px;">
            <h4 style="margin: 0; padding: 0;">Latency Trend</h4>
            <div style="display: flex; gap: 15px; margin-right: 100px;">
                <div style="display: flex; align-items: center; gap: 6px;">
                    <div style="width: 12px; height: 12px; background-color: #CBD5E1; border-radius: 3px;"></div>
                    <span style="font-size: 13px; color: #64748B;">1. Refine</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <div style="width: 12px; height: 12px; background-color: #94A3B8; border-radius: 3px;"></div>
                    <span style="font-size: 13px; color: #64748B;">2. Category</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <div style="width: 12px; height: 12px; background-color: #475569; border-radius: 3px;"></div>
                    <span style="font-size: 13px; color: #64748B;">3. Retrieval</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <div style="width: 12px; height: 12px; background-color: #1E293B; border-radius: 3px;"></div>
                    <span style="font-size: 13px; color: #64748B;">4. Generation</span>
                </div>
            </div>
        </div>
        """
        st.markdown(custom_title_and_legend, unsafe_allow_html=True)
        col_chart, _ = st.columns([200, 1])
        with col_chart:
            event = st.altair_chart(final_chart, use_container_width=True, on_select="rerun")
    return event
# ==============================================

