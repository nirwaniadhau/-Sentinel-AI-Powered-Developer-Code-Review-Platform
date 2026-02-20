from fastapi import APIRouter
from app.schemas.review_schema import AnalyzeRequest
from app.services.ai_service import analyze_code_with_groq

router = APIRouter()


@router.post("/analyze")
def analyze_code(request: AnalyzeRequest):

    result = analyze_code_with_groq(
        request.code,
        request.language
    )

    return result