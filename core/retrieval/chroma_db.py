import os
import chromadb
from dotenv import load_dotenv
from pathlib import Path
from service.Executor import EmbeddingTokenizerExecutor
from config import BASE_CHROMA_DIR_PATH, LATEST_FILE_PATH

load_dotenv()

ACTIVE_VERSION = os.getenv("CHROMA_ACTIVE_VERSION", "auto").strip()
# ==============================================




# ==============================================
# 1. 최신 ChromaDB 선택 내부 함수
# ==============================================
def _get_latest_chroma_directory(base_dir: Path) -> Path:
    
    if not LATEST_FILE_PATH.exists():
        print(f"[ChromaDB] '{LATEST_FILE_PATH}' 파일이 존재하지 않습니다. 기본 경로를 사용합니다.", flush=True)
        return base_dir
    
    if ACTIVE_VERSION == "auto":
        folder_name = LATEST_FILE_PATH.read_text(encoding='utf-8').strip()
        print(f"[ChromaDB] 최신 버전 사용: {folder_name}", flush=True)
        return base_dir / folder_name
    
    else:
        print(f"[ChromaDB] 환경변수 버전 사용: {ACTIVE_VERSION}", flush=True)
        return base_dir / ACTIVE_VERSION
# ==============================================




# ==============================================
# 2. 벡터DB 사용을 위한 변수
# ==============================================
ACTIVE_CHROMA_DIR = _get_latest_chroma_directory(BASE_CHROMA_DIR_PATH)

client = chromadb.PersistentClient(path=str(ACTIVE_CHROMA_DIR))
chuck_collection = client.get_or_create_collection("chatbot_content")
embedder = EmbeddingTokenizerExecutor(host="clovastudio.stream.ntruss.com")
# ==============================================




# ==============================================
# 3. ChromaDB에 데이터 넣는 함수 (admin 페이지에서 사용)
# ==============================================
def add_to_chromadb(db_id: int, doc_data: dict, collection=None) -> None:
    target_collection = collection if collection is not None else chuck_collection
    
    content = doc_data.get('content', '')
    embedded_vector = embedder.embed_query(content)
    created_at = doc_data.get('created_at')
    
    meta_dict = {
        "content_example_question"  : doc_data.get('content_example_question', ''),
        "category_path"             : doc_data.get('category_path', ''),
        "level0"                    : doc_data.get('level0', ''),
        "level1"                    : doc_data.get('level1', ''),
        "level2"                    : doc_data.get('level2', ''),
        "level3"                    : doc_data.get('level3', ''),
        "url"                       : doc_data.get('url', ''),
        "keyword"                   : doc_data.get('keyword', ''),
        "created_at"                : str(created_at)
    }
    
    target_collection.add(
        ids=[str(db_id)],
        documents=[content],
        embeddings=[embedded_vector],
        metadatas=[meta_dict]
    )
# ==============================================

