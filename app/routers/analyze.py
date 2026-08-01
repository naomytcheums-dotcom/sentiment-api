from fastapi import APIRouter, Depends, HTTPException

from app.auth import require_api_key
from app.schemas import AnalyzeRequest, AnalyzeResponse
from app.services.sentiment_analyzer import SentimentAnalysisError, analyze_sentiment

router = APIRouter(prefix="/api", tags=["sentiment"], dependencies=[Depends(require_api_key)])


@router.post("/analyze-sentiment", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest):
    try:
        result = analyze_sentiment(payload.text)
    except SentimentAnalysisError as exc:
        raise HTTPException(502, str(exc)) from exc

    return AnalyzeResponse(**result)
