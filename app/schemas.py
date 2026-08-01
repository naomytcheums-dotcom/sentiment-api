from typing import Literal

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=20000, description="The text to analyze.")


class AnalyzeResponse(BaseModel):
    sentiment: Literal["positive", "neutral", "negative"]
    confidence: float = Field(..., ge=0, le=1, description="Model's confidence in the sentiment label, 0-1.")
    tone: list[str] = Field(default_factory=list, description="Descriptive tone tags, e.g. 'sarcastic', 'urgent'.")
    explanation: str = Field(..., description="A short, human-readable justification for the verdict.")
