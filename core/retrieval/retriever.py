from core.retrieval.chroma_db   import embedder
from core.retrieval.utils       import log_search_results
from core.retrieval.query       import (
    build_category_filter,
    has_high_items,
    finalize,
    fallback,
    get_upper_level_info,
    build_docs_and_recommend,
    search_and_parse,
)
# ==============================================





# ==============================================
# 1. 유사도 계산 / 답변 참고 문서 선택 / 예시 질문 선택
# ==============================================
def retrieve_docs_and_recommendations(question: str, category: dict):
    query_embedding = embedder.embed_query(question)
    where = build_category_filter(category)
    
    # ---------------- 1차 검색 ----------------
    results_1 = search_and_parse(query_embedding, 6, where)
    log_search_results(results_1, where=where)

    if has_high_items(results_1):
        upper_key, upper_val = get_upper_level_info(category)
        top_docs, recommend = build_docs_and_recommend(query_embedding, results_1, recommend_count=2, upper_key=upper_key, upper_val=upper_val)
        return finalize(top_docs, recommend)
    
    # ---------------- 2차 검색 ----------------
    results_2 = search_and_parse(query_embedding, 8)
    combined = results_1[:2] + results_2
    log_search_results(results_2)
    
    if has_high_items(results_2):
        top_docs, recommend = build_docs_and_recommend(query_embedding, combined, recommend_count=4)
        return finalize(top_docs, recommend)

    # ---------------- Fallback ----------------
    return fallback(combined)
# ==============================================

