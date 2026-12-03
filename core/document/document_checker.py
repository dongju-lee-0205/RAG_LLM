
import pandas as pd
import dspy
import os
import re
from config import DOCUMENT_DATA_PATH
# ==============================================




# ==============================================
# 0. 환경 변수
# ==============================================
DOCS = pd.read_excel(DOCUMENT_DATA_PATH)
DOC_LIST_STR: str = "\n".join(f"[{row['id']}] {row['name']}" for _, row in DOCS.iterrows())

KEYWORDS = [
    "다운", "다운로드", "내려받", "받고 싶", "받을 수", "받아볼",
    "주세요", "주실 수", "줘", "줄 수", "보내줘", "보내주세요",
    "갖다줘", "가져다", "어디서", "어디에서", "어디 있", "어디에 있",
    "어떻게 받", "어떻게 구", "찾아줘", "찾아주세요", "구하고 싶",
    "필요해", "필요한데", "양식 있", "서식 있", "신청서", "동의서", 
    "약정서", "안내문", "안내서", "양식", "서식", "확약서", 
    "요청서", "목록", "사업계획서", "보고서", "통지서", "위임장", "약관", 
] + DOCS['name'].tolist()
# ==============================================




# ==============================================
# 1. 시그니처 정의
# ==============================================
class DocumentCheckSignature(dspy.Signature):
    """
    사용자가 특정 문서를 다운로드하거나 양식을 요청하는지 판단합니다.
    
    [반드시 -1을 반환해야 하는 경우]
    - 제도·서비스의 개념, 조건, 절차, 금리 등 정보를 묻는 질문
      예) "...", "...", "신청 조건이 어떻게 되나요?"
    - 특정 지역, 지점, 연락처를 묻는 질문
    - 문서명이 언급되더라도 다운로드·취득 의사가 명확하지 않은 경우
      예) "..."
    
    [문서 번호를 반환해야 하는 경우]
    - 특정 문서를 직접 다운로드하거나 취득하려는 의도가 명확한 경우
      예) "신청서 다운받고 싶어요", "양식 보내주세요", "서식 어디서 받나요?"
    """
    question = dspy.InputField(desc="사용자가 입력한 질문")
    document_list = dspy.InputField(desc="번호가 매겨진 다운로드 가능한 문서 목록. '[번호] 문서명' 형식")
    document_index = dspy.OutputField(
        desc=(
            "다운로드 의도가 명확할 때만 해당 문서 번호(정수) 반환. "
            "정보·개념 질문이거나 다운로드 의도가 불명확하면 반드시 -1 반환. "
            "문서명이 포함된 질문이라도 취득 요청이 아니면 -1."
        )
    )
# ==============================================




# ==============================================
# 2. 검증 함수
# ==============================================
def _safe_check(document_index: str, index_max: int) -> int:
    
    try:
        idx = int(document_index.strip())
    except (ValueError, AttributeError):
        numbers = re.findall(r'-?\d+', str(document_index))
        if not numbers:
            return -1
        idx = int(numbers[0])

    if idx == -1:
        print(f"[DOCUMENT]: 다운 의도 아님", flush=True)
        return -1
    
    if idx < 0 or idx >= index_max:
        print(f"[DOCUMENT]: 다운 의도 체크 실패", flush=True)
        return -1

    return idx
# ==============================================




# ==============================================
# 3. DocumentChecker 모듈 정의
# ==============================================
class DocumentChecker(dspy.Module):

    def __init__(self):
        super().__init__()
        self.predictor = dspy.Predict(DocumentCheckSignature)

    def forward(self, question: str):
        resp = self.predictor(
            question=question,
            document_list=DOC_LIST_STR
        )

        idx = _safe_check(resp.document_index, len(DOCS))

        if idx == -1:
            return dspy.Prediction(flag=False, name=None, url=None)

        matched_name = DOCS.iloc[idx]['name']
        matched_url = DOCS.iloc[idx]['url']

        return dspy.Prediction(
            flag=True,
            name=matched_name,
            url=matched_url
        )
# ==============================================




# ==============================================
# 4. pre-filter 함수
# ==============================================
def _has_document_relevance(question: str) -> bool:
    has_keywords = any(kw in question for kw in KEYWORDS)
    return has_keywords
# ==============================================




# ==============================================
# 5. 외부 호출 함수
# ==============================================
checker = DocumentChecker()

def document_check(question: str) -> dict:
    if not _has_document_relevance(question):
        return {"flag": False, "name": None, "url": None}
    
    result = checker(question=question)
    return {"flag": result.flag, "name": result.name, "url": result.url}
# ==============================================