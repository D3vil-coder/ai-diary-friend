# insights.py
# This file defines the API routes for generating and retrieving emotional insights.

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import uuid

# --- Application-Specific Imports ---
from database import get_db
from agents.insight_generator import insight_generator
from services.redis_service import redis_service
from models import UserInsight, EmotionalPattern

# --- Logging and Router Configuration ---
logger = logging.getLogger(__name__)
insights_router = APIRouter()

# --- Pydantic Models for Request and Response ---

class InsightRequest(BaseModel):
    user_id: uuid.UUID
    period: str  # e.g., "weekly" or "monthly"

class AllInsightRequest(BaseModel):
    user_id: uuid.UUID

class CustomInsightRequest(BaseModel):
    user_id: uuid.UUID
    start_date: datetime
    end_date: datetime

class InsightResponse(BaseModel):
    insights: List[Dict[str, Any]]
    generated_at: str
    period: str

# --- Helper Function for Persisting Insights ---

def _persist_insights(db: Session, user_id: uuid.UUID, insights_data: List[Dict[str, Any]]) -> List[UserInsight]:
    """
    Persists generated insights to the database.
    """
    persisted_insights = []
    try:
        for insight_item in insights_data:
            user_insight = UserInsight(
                user_id=user_id,
                insight_type=insight_item.get("type", "general"),
                content=insight_item.get("content", ""),
                confidence_score=insight_item.get("confidence", 0.0),
                tags=insight_item.get("tags", []),
                generated_date=datetime.utcnow()
            )
            db.add(user_insight)
            persisted_insights.append(user_insight)
        db.commit()
        for insight in persisted_insights:
            db.refresh(insight)
        return persisted_insights
    except Exception as e:
        db.rollback()
        logger.error(f"Error persisting insights to database: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to persist insights")

# --- API Endpoints ---

@insights_router.post("/custom", response_model=InsightResponse)
async def generate_custom_insights(
    request: CustomInsightRequest,
    db: Session = Depends(get_db)
):
    """
    Generates insights for a custom date range.
    """
    try:
        insights_data = await insight_generator.generate_custom_range_insights(
            user_id=request.user_id,
            start_date=request.start_date,
            end_date=request.end_date,
            db=db
        )
        
        persisted_insights = _persist_insights(db, request.user_id, insights_data)

        insights_for_response = [
            {
                "id": str(insight.id),
                "type": insight.insight_type,
                "content": insight.content,
                "confidence": insight.confidence_score,
                "generated_at": insight.generated_date.isoformat(),
                "period": "custom",
                "tags": insight.tags
            } for insight in persisted_insights
        ]

        return InsightResponse(
            insights=insights_for_response,
            generated_at="just_now",
            period="custom"
        )
        
    except Exception as e:
        logger.error(f"Error generating custom range insights: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate insights")

@insights_router.post("/all", response_model=InsightResponse)
async def generate_all_insights(
    request: AllInsightRequest,
    db: Session = Depends(get_db)
):
    """
    Generates insights from all of a user's journal entries.
    """
    try:
        insights_data = await insight_generator.generate_all_time_insights(
            user_id=request.user_id,
            db=db
        )
        
        persisted_insights = _persist_insights(db, request.user_id, insights_data)

        insights_for_response = [
            {
                "id": str(insight.id),
                "type": insight.insight_type,
                "content": insight.content,
                "confidence": insight.confidence_score,
                "generated_at": insight.generated_date.isoformat(),
                "period": "all-time",
                "tags": insight.tags
            } for insight in persisted_insights
        ]

        return InsightResponse(
            insights=insights_for_response,
            generated_at="just_now",
            period="all-time"
        )
        
    except Exception as e:
        logger.error(f"Error generating all-time insights: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate insights")

@insights_router.post("/weekly", response_model=InsightResponse)
async def generate_weekly_insights(
    request: InsightRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Generates weekly emotional insights for a user.
    """
    try:
        cached_insights = await redis_service.get_cached_insights(request.user_id)
        if cached_insights:
            return InsightResponse(
                insights=cached_insights,
                generated_at="cached",
                period="weekly"
            )
        
        insights_data = await insight_generator.generate_weekly_insights(
            user_id=request.user_id,
            db=db
        )
        
        persisted_insights = _persist_insights(db, request.user_id, insights_data)

        insights_for_response = [
            {
                "id": str(insight.id),
                "type": insight.insight_type,
                "content": insight.content,
                "confidence": insight.confidence_score,
                "generated_at": insight.generated_date.isoformat(),
                "period": "weekly",
                "tags": insight.tags
            } for insight in persisted_insights
        ]

        background_tasks.add_task(
            redis_service.cache_user_insights,
            request.user_id,
            insights_for_response,
            3600  # 1 hour cache
        )
        
        return InsightResponse(
            insights=insights_for_response,
            generated_at="just_now",
            period="weekly"
        )
        
    except Exception as e:
        logger.error(f"Error generating weekly insights: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate insights")

@insights_router.post("/monthly", response_model=InsightResponse)
async def generate_monthly_insights(
    request: InsightRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Generates monthly emotional insights for a user.
    """
    try:
        cache_key = f"{request.user_id}_monthly"
        cached_insights = await redis_service.get_cached_insights(cache_key)
        if cached_insights:
            return InsightResponse(
                insights=cached_insights,
                generated_at="cached",
                period="monthly"
            )
        
        insights_data = await insight_generator.generate_monthly_insights(
            user_id=request.user_id,
            db=db
        )
        
        persisted_insights = _persist_insights(db, request.user_id, insights_data)

        insights_for_response = [
            {
                "id": str(insight.id),
                "type": insight.insight_type,
                "content": insight.content,
                "confidence": insight.confidence_score,
                "generated_at": insight.generated_date.isoformat(),
                "period": "monthly",
                "tags": insight.tags
            } for insight in persisted_insights
        ]

        background_tasks.add_task(
            redis_service.cache_user_insights,
            cache_key,
            insights_for_response,
            7200  # 2 hour cache
        )
        
        return InsightResponse(
            insights=insights_for_response,
            generated_at="just_now",
            period="monthly"
        )
        
    except Exception as e:
        logger.error(f"Error generating monthly insights: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate insights")

@insights_router.get("/history/{user_id}")
async def get_insights_history(
    user_id: uuid.UUID,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Retrieves a user's historical insights.
    """
    try:
        insights = db.query(UserInsight).filter(
            UserInsight.user_id == user_id
        ).order_by(
            UserInsight.generated_date.desc()
        ).limit(limit).all()
        
        insights_data = [
            {
                "id": str(insight.id),
                "type": insight.insight_type,
                "content": insight.content,
                "confidence": insight.confidence_score,
                "generated_date": insight.generated_date.isoformat(),
                "tags": insight.tags or []
            } for insight in insights
        ]
        
        return {"insights": insights_data}
        
    except Exception as e:
        logger.error(f"Error getting insights history: {e}")
        raise HTTPException(status_code=500, detail="Failed to get insights history")

@insights_router.get("/patterns/{user_id}")
async def get_emotional_patterns(
    user_id: uuid.UUID,
    period: str = "weekly",
    db: Session = Depends(get_db)
):
    """
    Retrieves a user's emotional patterns.
    """
    try:
        cached_patterns = await redis_service.get_cached_patterns(user_id, period)
        if cached_patterns:
            return cached_patterns
        
        patterns = db.query(EmotionalPattern).filter(
            EmotionalPattern.user_id == user_id,
            EmotionalPattern.period == period
        ).order_by(
            EmotionalPattern.start_date.desc()
        ).limit(4).all()
        
        patterns_data = [
            {
                "period": pattern.period,
                "start_date": pattern.start_date.isoformat(),
                "end_date": pattern.end_date.isoformat(),
                "dominant_emotions": pattern.dominant_emotions or {},
                "avg_intensity": pattern.avg_intensity,
                "trend_direction": pattern.trend_direction,
                "total_entries": pattern.total_entries
            } for pattern in patterns
        ]
        
        await redis_service.cache_emotional_patterns(user_id, patterns_data, period)
        
        return {"patterns": patterns_data}
        
    except Exception as e:
        logger.error(f"Error getting emotional patterns: {e}")
        raise HTTPException(status_code=500, detail="Failed to get emotional patterns")
