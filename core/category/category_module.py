import json
import dspy
import os
import pandas as pd
from typing import List, Dict
from config import CATEGORY_DATA_PATH, CATEGORY_BRAIN_PATH, CATEGORY_TRAINSET_PATH
# ==============================================




# ==============================================
# 1. 시그니처 정의
# ==============================================
class SelectCategoryDepth(dspy.Signature):
    question = dspy.InputField(desc="사용자가 입력한 질문 내용")
    chosen_index = dspy.OutputField(desc="후보 중 가장 적합하다고 판단되는 카테고리의 인덱스")
# ==============================================




# ==============================================
# 2. Depth-Aware Classifier 정의
# ==============================================
class DepthAwareClassifier(dspy.Module):
    
    def __init__(self):
        super().__init__()
        cat_contents = "\n".join([f"[{i}] {cat['category_path']} : {cat['content']}" for i, cat in enumerate(get_all_category())])
        instructions = f"""사용자의 질문과 가장 관련성이 높은 카테고리의 인덱스를 반환합니다. 카테고리 경로와 내용 요약을 참고하여 질문의 핵심 의도와 가장 잘 맞는 하나를 선택합니다.
        [선택 가능한 카테고리 목록] {cat_contents} 반드시 위 목록에 존재하는 인덱스 숫자만 chosen_index로 출력하세요."""
        
        SelectCategoryDepth.__doc__ = instructions
        self.predictor = dspy.Predict(SelectCategoryDepth)
        
    def forward(self, question: str):
        resp = self.predictor(question=question)
        categories = get_all_category()
        idx = _safe_check(resp.chosen_index, len(categories))
        return dspy.Prediction(**_build_category_dict(categories[idx]["category_path"], idx))
# ==============================================




# ==============================================
# 3. 검증 함수
# ==============================================
def _safe_check(idx, len_category) -> int:
    try:
        return int(idx) if 0 <= int(idx) < len_category else 0
    except Exception:
        return 0


ALL_CATEGORIES: List[Dict] | None = None
def get_all_category() -> List[Dict]:
    global ALL_CATEGORIES
    if ALL_CATEGORIES is None:
        categories = json.loads(CATEGORY_DATA_PATH.read_text(encoding="utf-8"))
        ALL_CATEGORIES = [{"category_path": cat["category_path"], "content": cat["content"]} for cat in categories if cat.get("category_path")]
    return ALL_CATEGORIES


def _load_lookup() -> Dict[str, str]:
    df = pd.read_excel(CATEGORY_TRAINSET_PATH, engine='openpyxl')
    return dict(zip(df["question"].str.strip(), df["answer_category"].str.strip()))


def _build_category_dict(category_path: str, idx: int) -> dict:
    split = category_path.split(">")
    depth = len(split) - 1
    levels = {f"level{i}": (split[i] if i < len(split) else "") for i in range(4)}
    return {"chosen_index":idx, "depth":depth, **levels}


def _lookup_category(question: str) -> Dict | None:
    if question not in lookup_dict:
        return None
    
    category_paths = [c["category_path"] for c in get_all_category()]
    answer_category = lookup_dict[question]
    
    if answer_category not in category_paths:
        return None
    
    print("[CATEGORY]: lookup 매칭 성공", flush=True)
    return _build_category_dict(answer_category, category_paths.index(answer_category))
# ==============================================




# ==============================================
# 4. 모듈 레벨 로드
# ==============================================
def _load_classifier() -> DepthAwareClassifier:
    classifier = DepthAwareClassifier()
    
    if CATEGORY_BRAIN_PATH.exists():
        print("[CATEGORY]:  brain 로드 성공", flush=True)
        classifier.load(str(CATEGORY_BRAIN_PATH))
    else:
        print("[CATEGORY]:  brain 로드 실패", flush=True)
    return classifier
# ==============================================




# ==============================================
# 5. trainset을 이용하는 카테고리 선택 함수
# ==============================================
classifier  = _load_classifier()
lookup_dict = _load_lookup()

def select_category(question: str) -> Dict:
    result = _lookup_category(question)
    if result:
        return result
    
    return classifier(question=question)
# ==============================================


