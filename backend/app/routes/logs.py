# logs.py
# This file defines the API route for retrieving application logs from the database.

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

# --- Application-Specific Imports ---
from models import Log
from database import get_db

# --- Router Configuration ---
logs_router = APIRouter()

# --- Pydantic Model for Log Response ---
class LogResponse(BaseModel):
    id: int
    timestamp: datetime
    level: str
    message: str
    user_id: Optional[str] = None
    agent_name: Optional[str] = None

    class Config:
        from_attributes = True

# --- API Endpoint ---

@logs_router.get("", response_model=List[LogResponse])
async def get_logs(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Retrieves the latest logs from the database.
    This endpoint is useful for debugging and monitoring the application.
    """
    try:
        # Query the database for the most recent logs, up to the specified limit.
        logs = db.query(Log).order_by(Log.timestamp.desc()).limit(limit).all()
        return logs
    except Exception as e:
        # If there is an error fetching the logs, return a 500 internal server error.
        raise HTTPException(status_code=500, detail=f"Failed to fetch logs: {e}")