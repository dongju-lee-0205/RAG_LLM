import streamlit as st
# ==============================================




# ==============================================
# 통계 카드 컴포넌트
# ==============================================
def render_metric_cards(cards: list):
    parts = []
    
    for i, card in enumerate(cards):
        if i > 0:
            parts.append('<div class="metric-divider"></div>')
            
        parts.append(
            f'<div class="metric-item">'
            f'<div class="metric-label">{card["label"]}</div>'
            f'<div class="metric-value">{card["value"]}'
            f'<span class="metric-unit"> {card["unit"]}</span></div>'
            f'</div>'
        )

    inner = "".join(parts)
    
    html = (
        '<div class="card-block">'
        '<div class="metric-container">'
        + inner +
        '</div></div>'
    )
    
    st.markdown(html, unsafe_allow_html=True)
# ==============================================



