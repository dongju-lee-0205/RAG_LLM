TAB_OVERVIEW = "overview"
TAB_FALLBACK = "fallback"
TAB_LATENCY  = "latency"
TAB_CONTEXT  = "context"
TAB_CATEGORY = "category"

MENU_LABELS = {
    TAB_OVERVIEW    : "종합 대시보드",
    TAB_FALLBACK    : "Fallback 관리",
    TAB_LATENCY     : "Latency 분석",
    TAB_CONTEXT     : "RAG 문서 추가",
    TAB_CATEGORY    : "카테고리 탐색",
}

STATUS_PENDING  = "PENDING"
STATUS_RESOLVED = "RESOLVED"
STATUS_IGNORED  = "IGNORED"
STATUS_SUCCESS  = "SUCCESS"
STATUS_FALLBACK = "FALLBACK"

OVERVIEW_BADGE = {
    STATUS_SUCCESS  : ("🟢", "답변 완료"),
    STATUS_FALLBACK : ("🔴", "답변 실패")
}

STATUS_DISPLAY_MAP = {
    STATUS_PENDING  : "미해결",
    STATUS_RESOLVED : "해결",
    STATUS_IGNORED  : "무시",
}

SESSION_CURRENT_TAB      = "current_tab"
SESSION_TARGET_QUESTION  = "target_fallback_question"
SESSION_TARGET_LOG_ID    = "target_fallback_log_id"

STATUS_BADGE = {
    STATUS_DISPLAY_MAP["PENDING"]:  ("🔴", "미해결"),
    STATUS_DISPLAY_MAP["RESOLVED"]: ("🟢", "해결  "),
    STATUS_DISPLAY_MAP["IGNORED"]:  ("⚪", "무시  "),
}

LATENCY_STAGE_NAMES = {
    'latency_refine': '1. Refine',
    'latency_category': '2. Category',
    'latency_retrieval': '3. Retrieval',
    'latency_generation': '4. Generation'
}


from pathlib import Path

CHROMA_DIR             = Path(__file__).resolve().parent.parent
CATEGORY_TEMPLATE_PATH = CHROMA_DIR / "assets" / "category_template.html"