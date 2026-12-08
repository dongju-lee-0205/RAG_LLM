import dspy
import os
from config import REFINER_BRAIN_PATH
# ==============================================




# ==============================================
# 1. Signature 정의
# ==============================================
class QuestionRefinement(dspy.Signature):
    """
    사용자의 원본 질문에서 오타를 교정하고 맥락을 보완하여 완전한 질문으로 변환합니다.
    원본 질문이 무의미하거나 너무 짧아 맥락을 알 수 없다면 원본 그대로 반환합니다.
    ...
    """
    original_question = dspy.InputField(desc="사용자 원본 질문 (오타 포함 가능)")
    refined_question = dspy.OutputField(desc="오타가 교정되고 맥락이 추가된 완전한 질문 문장. {original_question}이 무의미하면 {original_question}을 그대로 반환.")
# ==============================================




# ==============================================
# 2. 검증 함수
# ==============================================
def _safe_check(original_input: str, llm_output: str) -> str:
    try:
        output = (llm_output or "").strip()
        orig_len = len(original_input.strip())
        max_len = max(35, orig_len * 6)
        
        if not output or len(output) > max_len:
            return original_input
        return llm_output
    except Exception:
        return original_input
# ==============================================




# ==============================================
# 3. QuestionRefiner 정의
# ==============================================
class QuestionRefiner(dspy.Module):
    
    def __init__(self):
        super().__init__()
        self.predictor = dspy.Predict(QuestionRefinement)

    def forward(self, original_question: str):
        refined = self.predictor(original_question=original_question)
        return dspy.Prediction(
            refined_question = _safe_check(original_question, refined.refined_question)
        )
# ==============================================




# ==============================================
# 4. 모듈 레벨 로드
# ==============================================
def _load_refiner() -> QuestionRefiner:
    refiner = QuestionRefiner()
    
    if REFINER_BRAIN_PATH.exists():
        print("[REFINER]:   brain 로드 성공", flush=True)
        refiner.load(str(REFINER_BRAIN_PATH))
    else:
        print("[REFINER]:   brain 로드 실패", flush=True)
    return refiner
# ==============================================




# ==============================================
# 5. 질문 교정 함수 (Public API)
# ==============================================
refiner = _load_refiner()

def refine_question(original_question: str) -> str:
    result = refiner(original_question=original_question)
    print(f"\n[REFINER]: \"{original_question}\" → \"{result.refined_question}\"", flush=True)
    return result.refined_question
# ==============================================