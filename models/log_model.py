# Postgre 테이블의 컬럼이랑 똑같아야 합니다.
# save 함수 편하게 쓰기 위한 class 입니다.

from sqlalchemy import Column, Integer, Text, TIMESTAMP, Boolean, ARRAY, REAL, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.schema import MetaData
from sqlalchemy.sql import func
from db.database import Base

# 스키마 지정
metadata = MetaData(schema="...")
# ==============================================




# ==============================================
# 1. 홈페이지 로그 모델
# ==============================================
class HomepageLog(Base):
    __tablename__   = "..."
    __table_args__  = {'schema': '...'}

    id                  = Column(Integer, primary_key=True, index=True)
    raw_question        = Column(Text)
    question            = Column(Text, nullable=False)
    answer              = Column(Text, nullable=False)
    timestamp           = Column(TIMESTAMP, server_default=func.now())
    device_id           = Column(Text)
    user_agent          = Column(Text)
    client_ip           = Column(Text)
    
    is_fallback         = Column(Boolean)
    fallback_status     = Column(String(20))
    suggested_questions = Column(ARRAY(Text))
    referenced_docs     = Column(JSONB)
    num_docs            = Column(Integer)
    latency_refine      = Column(REAL)
    latency_category    = Column(REAL)
    latency_retrieval   = Column(REAL)
    latency_generation  = Column(REAL)
    total_latency       = Column(REAL)
# ==============================================
