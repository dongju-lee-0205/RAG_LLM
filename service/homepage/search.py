import time
import asyncio
from sqlalchemy.orm import Session

from db.crud_log_homepage               import save_homepagelog_to_db, check_homepage_first_visit
from core.guardrail.guardrail_module    import check_input
from core.guardrail.service             import handle_blocked_question
from core.refiner.refiner_module        import refine_question
from core.category.category_module      import select_category
from core.document.document_checker     import document_check
from core.retrieval.utils               import DEFAULT_RECOMMEND_QUESTIONS, format_answer
from core.retrieval.generator_hcx003    import answer_generator_hcx003
from core.retrieval.generator_hcx007    import answer_generator_hcx007
from core.retrieval.retriever           import retrieve_docs_and_recommendations
from config                             import fast_lm
# ======================================




# ==============================================
# 1. 유틸 함수
# ==============================================
def lap(t: float) -> float:
    return round(time.time() - t, 3)

def call_lm(use_fast: bool, f, *a):
    return fast_lm(f, *a) if use_fast else f(*a)
# ==============================================




# ==============================================
# 2. 메인 검색 함수
# ==============================================
async def run_search(raw_question: str, device_id: str, client_ip: str, user_agent: str, db: Session, use_fast: bool = False, collection = None):
    
    # ---------------- 1. 질문 정제 단계 ----------------
    t_start = t0 = time.time()
    guardrail_result, question_refined, formatted_answer = await asyncio.gather(
        asyncio.to_thread(check_input, raw_question),
        asyncio.to_thread(call_lm, use_fast, refine_question, raw_question),
        asyncio.to_thread(check_homepage_first_visit, db, device_id)
    )

    if guardrail_result["intent"] != "PASS":
        lat_refine = lap(t0)
        return handle_blocked_question(db, guardrail_result["intent"], raw_question, question_refined, device_id, user_agent, client_ip, lat_refine, lap(t_start), formatted_answer)

    lat_refine = lap(t0)

    # ---------------- 2. 카테고리 선택 단계 ----------------
    t1 = time.time()
    category_metadata, is_document = await asyncio.gather(
        asyncio.to_thread(call_lm, use_fast, select_category, question_refined),
        asyncio.to_thread(call_lm, use_fast, document_check, question_refined),
    )
    lat_category = lap(t1)

    if is_document['flag']:
        formatted_answer += format_answer(f"해당 [{is_document['name']}] 문서는 아래의 링크에서 다운받을 수 있습니다.", is_document['url'])
        save_homepagelog_to_db(db, raw_question, question_refined, formatted_answer, device_id, user_agent, client_ip, False, DEFAULT_RECOMMEND_QUESTIONS, None, 0, lat_refine, lat_category, None, None, lap(t_start))
        return {"question": question_refined, "answer": formatted_answer, "device_id": device_id, "url": is_document['url'], "keywords": [], "similar_questions": DEFAULT_RECOMMEND_QUESTIONS}

    # ---------------- 3. 문서 선택 단계 ----------------
    t2 = time.time()
    top_docs, suggested_questions, url, keyword, referenced_docs = await asyncio.to_thread(retrieve_docs_and_recommendations, question_refined, category_metadata)
    lat_retrieval = lap(t2)

    if len(top_docs) == 0:
        formatted_answer += format_answer("죄송하지만 문의하신 내용만으로는 정확한 확인이 어려워, 먼저 아래의 질문들을 추천해 드립니다.", '')
        save_homepagelog_to_db(db, raw_question, question_refined, formatted_answer, device_id, user_agent, client_ip, True, suggested_questions, referenced_docs, len(referenced_docs), lat_refine, lat_category, lat_retrieval, None, lap(t_start))
        return {"question": question_refined, "answer": formatted_answer, "device_id": device_id, "url": '', "keywords": [], "similar_questions": suggested_questions}

    # ---------------- 4. 답변 생성 단계 ----------------
    t3 = time.time()
    raw_answer, is_fallback = await asyncio.to_thread(answer_generator_hcx007, question_refined, top_docs)
    # answer_generator으로 변경 시, HCX-003(기존버전) 사용 가능
    
    lat_generation = lap(t3)
    formatted_answer += format_answer(raw_answer, url)
    
    save_homepagelog_to_db(db, raw_question, question_refined, formatted_answer, device_id, user_agent, client_ip, is_fallback, suggested_questions, referenced_docs, len(referenced_docs), lat_refine, lat_category, lat_retrieval, lat_generation, lap(t_start))
    return {"question": question_refined, "answer": formatted_answer, "device_id": device_id, "url": url, "keywords": keyword, "similar_questions": suggested_questions}
# ==============================================
