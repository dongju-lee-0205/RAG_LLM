import pandas as pd
import streamlit as st
from chroma.config.constants import (
    STATUS_PENDING, STATUS_RESOLVED, STATUS_IGNORED,
    STATUS_DISPLAY_MAP, STATUS_FALLBACK
)
# ==============================================




# ==============================================
# 1. 로그 테이블 헤더 렌더링
# ==============================================
def render_log_table_header():
    st.markdown("""
    <div class="log-table-header">
        <span>Status</span>
        <span>Timestamp</span>
        <span>Latency</span>
        <span>Question</span>
    </div>
    """, unsafe_allow_html=True)

def render_log_section(df_display: pd.DataFrame, section_key: str, badge_map: dict, on_expand):
    with st.container(key=section_key):
        for _, row in df_display.iterrows():
            total_s = f"{float(row['total_latency']):.1f}s" if row.get('total_latency') else "0.0s"
            question = row['question'][:35] + "..." if len(row['question']) > 35 else row['question']
            circle, label = badge_map[row['status']]
            summary_text = f"{circle} {label}\t\t{row['time']}\t\t{total_s:>5}\t\t{question}"
            with st.expander(summary_text):
                on_expand(row)
# ==============================================




# ==============================================
# 2. safe 함수
# ==============================================
def _safe_float(val) -> float:
    return 0.0 if pd.isna(val) or val is None else float(val)

def _format_time(val) -> str:
    return "0.00s" if pd.isna(val) or val is None else f"{float(val):.2f}s"
# ==============================================




# ==============================================
# 3. 로그 상세 정보 렌더링
# ==============================================
def _render_question_and_answer(row):
    with st.container():
        st.markdown("**질문**")
        st.markdown(f"{row['question']}")
        st.write("")
        
    with st.container():
        st.markdown("**답변**")
        st.markdown(f"{row['answer']}")
        st.write("")
        
    if row.get('suggested_questions'):
        with st.container():
            st.markdown("**추천 질문**")
            for q in row['suggested_questions']:
                st.markdown(f"- {q}")
# ==============================================




# ==============================================
# 4. 대기 시간 메트릭스 렌더링
# ==============================================
def _render_latency_metrics(row):
    with st.container():
        st.markdown("**단계별 시간**")
        
        val_refine = row.get('latency_refine')
        val_category = row.get('latency_category')
        val_retrieval = row.get('latency_retrieval')
        val_llm = row.get('latency_generation')
        total_time = _safe_float(row.get('total_latency'))
        
        total_color = "#ef4444" if total_time >= 5.0 else "#22c55e"
        
        receipt_html = f"""
        <div class="latency-metrics-box">
            <div class="latency-row"><span>질문 정제</span><span>{_format_time(val_refine)}</span></div>
            <div class="latency-row"><span>카테고리 검색</span><span>{_format_time(val_category)}</span></div>
            <div class="latency-row"><span>문서 검색</span><span>{_format_time(val_retrieval)}</span></div>
            <div class="latency-row" style="margin-bottom: 12px;"><span>답변 생성</span><span>{_format_time(val_llm)}</span></div>
            <hr class="latency-divider">
            <div class="latency-total"><span>총 소요</span><span style="color: {total_color};">{total_time:.2f}s</span></div>
        </div>"""
        
        st.markdown(receipt_html, unsafe_allow_html=True)
        st.write("")
# ==============================================




# ==============================================
# 5. 참고 문서 렌더링
# ==============================================
def _render_referenced_docs(docs):
    with st.container():
        st.markdown("**참고 문서**")
        if docs and isinstance(docs, list):
            for i, doc in enumerate(docs):
                sim = doc.get("similarity", 0.0)
                content = doc.get("content", "내용 없음")
                title = content.replace('\n', ' ')[:25] + "..."
                html_content = content.replace('\n', '<br>')
                
                sim_color = "#ef4444" if float(sim) < 0.6 else "#22c55e"
                
                custom_html = f"""
                <details class="ref-doc-details">
                    <summary class="ref-doc-summary">
                        <span class="ref-doc-title">
                            <span class="ref-doc-icon">▶</span> {i+1}. {title}
                        </span>
                        <span style="font-weight: bold; font-size: 0.9em; color: {sim_color};">
                            {sim:.2f}
                        </span>
                    </summary>
                    <div class="ref-doc-content">
                        {html_content}
                    </div>
                </details>
                """
                st.markdown(custom_html, unsafe_allow_html=True)
        else:
            st.caption("검색 결과가 없습니다.")
# ==============================================




# ==============================================
# 6. fallback 액션 버튼
# ==============================================
def _render_action_buttons(row, on_status_change, on_add_document):
    st.divider()
    btn1, btn2, btn3, btn4 = st.columns(4)
    with btn1:
        if st.button("답변 추가", key=f"add_btn_{row['id']}", use_container_width=True):
            on_add_document(row['id'], row['question'])
    with btn2:
        if st.button("상태 초기화", key=f"rollback_btn_{row['id']}", use_container_width=True):
            on_status_change(row['id'], STATUS_PENDING)
    if row['status'] == STATUS_DISPLAY_MAP[STATUS_PENDING]:
        with btn3:
            if st.button("무시", key=f"ignore_btn_{row['id']}", use_container_width=True):
                on_status_change(row['id'], STATUS_IGNORED)
        with btn4:
            if st.button("해결 완료", key=f"resolve_btn_{row['id']}", use_container_width=True):
                on_status_change(row['id'], STATUS_RESOLVED)
# ==============================================




# ==============================================
# 7. 로그 상세 정보 렌더링
# ==============================================
def render_log_details(row, is_fallback_page=False, on_status_change=None, on_add_document=None):
    if is_fallback_page and row['status'] == STATUS_DISPLAY_MAP.get(STATUS_RESOLVED, "해결"):
        st.markdown("<span class='status-resolved'></span>", unsafe_allow_html=True)
        
    st.write("")
    col1, col2 = st.columns(2, gap='large')
    with col1:
        _render_question_and_answer(row)
    with col2:
        _render_latency_metrics(row)
        st.write("")
        _render_referenced_docs(row.get('referenced_docs', []))
        
    st.write("")
    
    if is_fallback_page:
        if on_status_change and on_add_document:
            _render_action_buttons(row, on_status_change, on_add_document)
    else:
        if row['status'] == STATUS_FALLBACK:
            st.info("이 항목에 대한 조치는 사이드바의 **[Fallback 관리]** 탭을 이용해 주세요.")
# ==============================================
