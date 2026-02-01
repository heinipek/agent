from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime

class Item(BaseModel):
    source: str
    title: str
    url: Optional[HttpUrl] = None
    published: Optional[datetime] = None
    summary: Optional[str] = None
    raw_text: Optional[str] = None
    kind: str  # esim. "news" tai "alert"

class Analysis(BaseModel):
    summary: str
    risk_score: int  # 0-100
    risk_level: str  # "LOW" | "MEDIUM" | "HIGH"
    top_reasons: List[str]
    dedup_key: Optional[str] = None
