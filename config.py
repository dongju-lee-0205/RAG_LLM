import os
import dspy
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()
# ==============================================




# ==============================================
# 0. OpenAI API Key 설정
# ==============================================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
FAST_LM = dspy.LM("gpt-4o-mini", api_key=OPENAI_API_KEY)
PRO_LM = dspy.LM("gpt-4.1", api_key=OPENAI_API_KEY)

dspy.configure(lm=PRO_LM)

def fast_lm(func, *args):
    with dspy.context(lm=FAST_LM):
        return func(*args)
# ========================================




# ==============================================
# 1. 데이터 경로 모음집
# ==============================================
DATA_DIR                = Path(__file__).resolve().parent / "data"

DOCUMENT_DATA_PATH      = DATA_DIR / "document" / "data.xlsx"
CATEGORY_BRAIN_PATH     = DATA_DIR / "category" / "brain.json"
CATEGORY_TRAINSET_PATH  = DATA_DIR / "category" / "trainset.xlsx"
REFINER_BRAIN_PATH      = DATA_DIR / "refiner"  / "brain.json"
REFINER_TRAINSET_PATH   = DATA_DIR / "refiner"  / "trainset.xlsx"

RAW_DIR                 = DATA_DIR / "raw"
ADDITIONAL_DATA_PATH    = RAW_DIR  / "additional_data.json"
BRANCH_DATA_PATH        = RAW_DIR  / "branch_data.json"

CRAWLING_HTML_DIR       = RAW_DIR  / "capture_html"
INDEX_JSON_PATH         = CRAWLING_HTML_DIR / "_index.json"

PROCESSED_DIR           = DATA_DIR / "processed"
CHUNKS_DATA_PATH        = PROCESSED_DIR / "chunks_output.xlsx"
CATEGORY_DATA_PATH      = PROCESSED_DIR / "category_data.json"
# ==============================================




# ==============================================
# 2. retrieval/chroma.py
# ==============================================
BASE_CHROMA_DIR_PATH    = Path(os.getenv('CHROMA_PERSIST_DIRECTORY'))
LATEST_FILE_PATH        = BASE_CHROMA_DIR_PATH / "latest.txt"
# ==============================================





