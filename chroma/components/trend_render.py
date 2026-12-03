import streamlit as st
import pandas as pd
import altair as alt
# ==============================================




# ==============================================
# 1. Activity Trend 컴포넌트
# ==============================================
def render_weekly_trend(chart_df: pd.DataFrame, title: str):
    chart_df['date'] = pd.to_datetime(chart_df['date'])
    nearest = alt.selection_point(nearest=True, on="mouseover", fields=["date"], empty=False)
    
    # 메인 선
    line = alt.Chart(chart_df).mark_line(
        color="#ff4b4b", strokeWidth=2
    ).encode(
        x=alt.X('date:T', axis=alt.Axis(title=None, format="%m/%d", labelAngle=-45, labelAlign='right', labelBaseline='middle')),
        y=alt.Y('count:Q', axis=alt.Axis(title=None, tickMinStep=1), scale=alt.Scale(zero=True))
    )
    
    # 마우스 오버 시 나타나는 수직선과 툴팁
    rule = alt.Chart(chart_df).mark_rule(
        color="#aaaaaa", strokeDash=[4, 4]
    ).encode(
        x='date:T',
        opacity=alt.condition(nearest, alt.value(1), alt.value(0)),
        tooltip=[
            alt.Tooltip('date:T', title='날짜', format='%Y-%m-%d'),
            alt.Tooltip('count:Q', title='건수')
        ]
    ).add_params(nearest)
    
    # 마우스 오버 시 나타나는 포인트
    points = line.mark_point(
        color="#ff4b4b", size=60
    ).encode(
        opacity=alt.condition(nearest, alt.value(1), alt.value(0))
    )
    
    chart = (line + rule + points).properties(height=280).configure(background="#ffffff").configure_view(strokeWidth=0)
    
    with st.container(key="chart_block"):
        st.markdown(f"#### {title}")
        col_chart, _ = st.columns([200, 1])
        with col_chart:
            st.altair_chart(chart, use_container_width=True)
# ==============================================
