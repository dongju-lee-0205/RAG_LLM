from typing import Dict, List
from core.retrieval.chroma_db import chuck_collection
from core.retrieval.utils import THRESHOLD, DEFAULT_RECOMMEND_QUESTIONS, log_final_results
# ==============================================





# ==============================================
# 1. DB 조회 레이어
# ==============================================
def _query_vector_db(query_embedding, n_results: int, where=None) -> dict:
    return chuck_collection.query(query_embeddings=[query_embedding], n_results=n_results, where=where, include=["distances", "metadatas", "documents"])

def _parse_query_results(res: dict) -> list[dict]:
    ids = res["ids"][0]
    docs = res["documents"][0]
    metas = res["metadatas"][0]
    similarities = [1 - dist for dist in res["distances"][0]]
    
    results = [
        {
            "id":               ids[i],
            "similarity":       similarities[i],
            "content":          docs[i],
            "example_question": metas[i].get("content_example_question"),
            "url":              metas[i].get("url"),
            "keyword":          metas[i].get("keyword"),
        }
        for i in range(len(ids))
    ]
    return sorted(results, key=lambda x: x["similarity"], reverse=True)

def search_and_parse(query_embedding, n_results: int, where=None) -> list[dict]:
    return _parse_query_results(_query_vector_db(query_embedding, n_results, where))

def has_high_items(results: List[Dict]) -> bool:
    return any(item["similarity"] >= THRESHOLD for item in results)
# ==============================================





# ==============================================
# 2. 카테고리 필터 레이어
# ==============================================
def build_category_filter(category: dict) -> dict:
    if not category or "depth" not in category:
        return {}

    depth = category.get("depth")
    if depth == 0:
        val = category.get("level0", "")
        return {"level0": val} if val else {}
    else :
        key = f"level{depth}"
        val = category.get(key, "")
        return {key: val} if val else {}

def get_upper_level_info(category: dict) -> tuple[str, str]:
    depth = category.get("depth", 0) or 0
    key = f"level{depth - 1}" if depth > 0 else "level0"
    return key, category.get(key, "")
# ==============================================





# ==============================================
# 3. 결과 선택 레이어
# ==============================================
def _select_top_docs(results: List[Dict], max_count: int = 3) -> List[Dict]:
    return [item for item in results if item["similarity"] >= THRESHOLD][:max_count]

def _select_recommend_questions(results: List[Dict], top_ids: set, max_count: int) -> List[Dict]:
    used, recommend = set(), []
    for item in results:
        if item["id"] in top_ids or item["example_question"] in used:
            continue
        used.add(item["example_question"])
        recommend.append(item)

    return recommend[:max_count]
# ==============================================





# ==============================================
# 4. 반환 포맷 레이어
# ==============================================
def _extract_url_keyword(top_docs: list[Dict]) -> tuple[str, str]:
    if not top_docs:
        return "", ""
    first = top_docs[0]
    url = "" if str(first["url"]) == "NaN" else first["url"]
    return url, first["keyword"]

def _format_return_data(top_docs: List[Dict], recommend: List[Dict], attempted_docs: List[Dict]) -> tuple:
    url, keyword = _extract_url_keyword(top_docs)
    log_docs = [{"content": item["content"], "similarity": float(item["similarity"])} for item in attempted_docs]

    recommend_strings = [item["example_question"] for item in recommend]
    recommend_strings += DEFAULT_RECOMMEND_QUESTIONS

    return [item["content"] for item in top_docs], recommend_strings[:4], url, keyword, log_docs

def finalize(top_docs: List[Dict], recommend: List[Dict], attempted_docs: List[Dict] = None) -> tuple:
    if attempted_docs is None:
        attempted_docs = top_docs
        
    result = _format_return_data(top_docs, recommend, attempted_docs)
    log_final_results(result)
    return result

def fallback(results: List[Dict]) -> tuple:
    used, recommend = set(), []
    for item in results:
        if item["example_question"] in used:
            continue
        used.add(item["example_question"])
        recommend.append(item)
        
    return finalize([], recommend[:4], results[:3])
# ==============================================





# ==============================================
# 5. 복합 로직
# ==============================================
def _get_upper_level_category_example_questions(query_embedding, upper_key: str, upper_val: str, recommend: list, top_docs: list):
    res = _query_vector_db(query_embedding, n_results=8, where=({upper_key: upper_val} if upper_val else None))
    results = _parse_query_results(res)
    
    existing_ids = {item["id"] for item in recommend} | {item["id"] for item in top_docs}
    filtered = [item for item in results if item["id"] not in existing_ids]

    recommend += filtered[:4-len(recommend)]
    return recommend

def build_docs_and_recommend(query_embedding, results: List[Dict], recommend_count: int, upper_key: str = None, upper_val: str = None) -> tuple[List[Dict], List[Dict]]:
    top_docs = _select_top_docs(results, max_count=3)
    top_ids = {item["id"] for item in top_docs}
    recommend = _select_recommend_questions(results, top_ids, max_count=recommend_count)
    
    if upper_key is not None:
        recommend = _get_upper_level_category_example_questions(query_embedding, upper_key, upper_val, recommend, top_docs)
    return top_docs, recommend
# ==============================================


