# 레거시 코드입니다. DB를 연결하는 방법은 psycopg2를 이용한 방법과 SQLAlchemy를 이용한 방법이 있습니다.
# psycopg2는 DB를 직접 건드리는 방법이라 간단하지만, SQLAlchemy가 더 개선된 방향입니다.
# psycopg2는 core/ 밑의 여러가지 dspy brain을 만드는 과정에서 사용됩니다.
# 나중에 SQLAlchemy로 통일해주세요.

import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
# ==============================================




# ==============================================
# 1. DB 연결 함수
# ==============================================
def get_db_connection():
    try:
        conn = psycopg2.connect(
            host        = os.getenv("DATABASE_HOST"),
            port        = os.getenv("DATABASE_PORT"),
            dbname      = os.getenv("DATABASE_DBNAME"),
            user        = os.getenv("DATABASE_USER"),
            password    = os.getenv("DATABASE_PASSWORD")
        )
        return conn
    except Exception as e:
        raise RuntimeError(f"DB 연결 실패: {e}")
# ==============================================

