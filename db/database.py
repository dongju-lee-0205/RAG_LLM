# SQLAlchemy 사용하는 데이터베이스 연결 코드

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# 현재 파일의 상위 디렉토리 경로 계산
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# 상위 디렉토리의 .env 경로
env_path = os.path.join(BASE_DIR, ".env")

# .env 로드
load_dotenv(dotenv_path=env_path)

# DB정보 load
DATABASE_DBNAME     = os.getenv('DATABASE_DBNAME')
DATABASE_USER       = os.getenv('DATABASE_USER')
DATABASE_PASSWORD   = os.getenv('DATABASE_PASSWORD')
DATABASE_HOST       = os.getenv('DATABASE_HOST')
DATABASE_PORT       = os.getenv('DATABASE_PORT')

# 데이터베이스 URL 구성
DATABASE_URL = f"postgresql://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_DBNAME}"

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping   = True,   # 커넥션이 살아있는지 확인
    pool_recycle    = 300,     # 300초(5분) 지난 커넥션은 버리고 새로 생성
    pool_size       = 10,         # 기본 연결 수
    max_overflow    = 20,      # 최대 초과 연결 수
    pool_timeout    = 30,      # 연결 대기 시간
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()