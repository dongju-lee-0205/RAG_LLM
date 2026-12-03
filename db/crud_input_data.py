from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
# ==============================================




# ==============================================
# 1. input_data 테이블에 데이터 1개 넣는 함수 (admin 페이지에서 사용)
# ==============================================
def insert_to_postgres(db: Session, doc_data: dict) -> int:
    insert_query = text("""
        INSERT INTO ...
        (content, content_example_question, level0, level1, level2, level3,
         category_path, url, created_at, status, keyword)
        VALUES (:content, :content_example_question, :level0, :level1, :level2, :level3,
                :category_path, :url, :created_at, :status, :keyword)
        RETURNING id;
    """)
    
    doc_data['created_at'] = datetime.now()
    if 'status' not in doc_data:
        doc_data['status'] = False
        
    result = db.execute(insert_query, doc_data)
    new_id = result.scalar()
    db.commit()
    
    return new_id
# ==============================================




# ==============================================
# 2. 테이블 초기화
# ==============================================
def truncate_input_data(db: Session) -> None:
    db.execute(text("TRUNCATE TABLE ... RESTART IDENTITY CASCADE;"))
# ==============================================




# ==============================================
# 3. insert 쿼리
# ==============================================
def insert_multiple_to_postgres(db: Session, docs_data: list) -> None:
    insert_query = text("""
        INSERT INTO ...
        (content, content_example_question, level0, level1, level2, level3,
         category_path, url, created_at, status, keyword)
        VALUES (:content, :content_example_question, :level0, :level1, :level2, :level3,
                :category_path, :url, :created_at, :status, :keyword)
    """)
    db.execute(insert_query, docs_data)
# ==============================================




# ==============================================
# 4. get 쿼리
# ==============================================
def get_all_input_data(db: Session) -> list:
    query = text("""
        SELECT id, content, content_example_question, category_path,
               level0, level1, level2, level3, url, keyword, created_at
        FROM ...
    """)
    result = db.execute(query).mappings().all()
    return [dict(row) for row in result]
# ==============================================


