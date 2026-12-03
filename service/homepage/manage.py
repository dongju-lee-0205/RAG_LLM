import json
from sqlalchemy.orm import Session
from config                     import ADDITIONAL_DATA_PATH
from db.crud_input_data         import insert_to_postgres
from core.retrieval.chroma_db   import add_to_chromadb
# ==============================================




# ==============================================
# 1. 새 문서를 JSON에 추가 -> Postgres 저장 -> ChromaDB 검색 인덱스에 추가합니다
# ==============================================
def process_and_append_document(db: Session, doc_data_dict: dict) -> int:
    
    # --------- 카테고리 경로 및 키워드 생성 ----------
    levels = [doc_data_dict["level0"], doc_data_dict["level1"], doc_data_dict["level2"], doc_data_dict["level3"]]
    valid_levels = [level.strip() for level in levels if level.strip()]
    doc_data_dict["category_path"] = ">".join(valid_levels)
    doc_data_dict["keyword"] = valid_levels[-1] if valid_levels else ""

    # ---------- additional_data.json에 새 문서 추가 ----------
    data_list = json.loads(ADDITIONAL_DATA_PATH.read_text(encoding='utf-8'))
    data_list.append(doc_data_dict)
    ADDITIONAL_DATA_PATH.write_text(json.dumps(data_list, ensure_ascii=False, indent=2), encoding='utf-8')
    
    # --------- Postgres에 새 문서 추가 ----------
    new_db_id = insert_to_postgres(db, doc_data_dict)
    add_to_chromadb(new_db_id, doc_data_dict)
    
    return new_db_id
# ==============================================
