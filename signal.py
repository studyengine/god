from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid

class SignalRequest(BaseModel):
    broker: str
    pair: str
    strategy: str
    timeframe: int

class SignalResponse(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    direction: str
    confidence: float
    analysis: str
    model: str
    broker: str
    pair: str
    strategy: str
    timeframe: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)