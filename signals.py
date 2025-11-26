from fastapi import APIRouter, HTTPException, Request
from models.signal import SignalRequest, SignalResponse
from services.ai_analyzer import AIAnalyzer
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/analyze", response_model=SignalResponse)
async def analyze_market(signal_request: SignalRequest, request: Request):
    db = request.app.state.db
    
    try:
        # Initialize AI Analyzer
        analyzer = AIAnalyzer()
        
        # Perform AI analysis
        signal = await analyzer.analyze_trading_signal(
            broker=signal_request.broker,
            pair=signal_request.pair,
            strategy=signal_request.strategy,
            timeframe=signal_request.timeframe
        )
        
        # Store signal in database
        await db.signals.insert_one(signal.dict())
        
        return signal
        
    except Exception as e:
        logger.error(f"Error analyzing market: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.get("/history")
async def get_signal_history(request: Request, limit: int = 50):
    db = request.app.state.db
    
    signals = await db.signals.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit).to_list(limit)
    return {"signals": signals, "count": len(signals)}