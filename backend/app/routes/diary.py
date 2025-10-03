# diary.py
# This file defines the API routes for managing diary entries.

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging
import uuid

# --- Application-Specific Imports ---
from database import get_db
from agents.emotional_analyzer import emotion_analyzer
from agents.memory_manager import memory_manager
from models import JournalEntry, User

# --- Logging and Router Configuration ---
logger = logging.getLogger(__name__)
diary_router = APIRouter()

# --- Pydantic Models for Request and Response ---

class DiaryEntry(BaseModel):
    content: str
    user_id: uuid.UUID
    entry_type: Optional[str] = "journal"

class DiaryEntryResponse(BaseModel):
    id: str
    content: str
    emotion_analysis: Dict[str, Any]
    created_at: str

# --- API Endpoints ---

@diary_router.post("/entry", response_model=DiaryEntryResponse)
async def create_diary_entry(
    entry_data: DiaryEntry,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Creates a new diary entry, analyzes its emotional content, and stores it.
    """
    try:
        # Analyze the emotional content of the diary entry.
        emotion_data = await emotion_analyzer.analyze_entry(entry_data.content)
        
        # Create a new journal entry in the database.
        db_entry = JournalEntry(
            user_id=entry_data.user_id,
            content=entry_data.content,
            primary_emotion=emotion_data.get("primary_emotion"),
            emotion_category=emotion_data.get("emotion_category"),
            emotion_intensity=emotion_data.get("intensity"),
            secondary_emotions=emotion_data.get("secondary_emotions", []),
            entities=emotion_data.get("entities", []),
            themes=emotion_data.get("themes", []),
            word_count=emotion_data.get("word_count", 0),
            entry_type=entry_data.entry_type or "journal"
        )
        
        db.add(db_entry)
        db.commit()
        db.refresh(db_entry)
        
        # Store the entry in the vector database as a background task for semantic search.
        background_tasks.add_task(
            memory_manager.store_memory,
            str(db_entry.id),
            entry_data.content,
            emotion_data,
            str(entry_data.user_id)
        )
        
        return DiaryEntryResponse(
            id=str(db_entry.id),
            content=db_entry.content,
            emotion_analysis=emotion_data,
            created_at=db_entry.entry_date.isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error creating diary entry: {e}")
        raise HTTPException(status_code=500, detail="Failed to create diary entry")

@diary_router.get("/entries/{user_id}")
async def get_diary_entries(
    user_id: uuid.UUID,
    limit: int = 20,
    days_back: int = 30,
    db: Session = Depends(get_db)
):
    """
    Retrieves a list of recent diary entries for a user.
    """
    try:
        # Calculate the cutoff date for retrieving entries.
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        # Query the database for recent entries.
        entries = db.query(JournalEntry).filter(
            JournalEntry.user_id == user_id,
            JournalEntry.entry_date >= cutoff_date
        ).order_by(
            JournalEntry.entry_date.desc()
        ).limit(limit).all()
        
        # Format the entries for the response.
        entries_data = []
        for entry in entries:
            entries_data.append({
                "id": str(entry.id),
                "content": entry.content,
                "entry_date": entry.entry_date.isoformat(),
                "primary_emotion": entry.primary_emotion,
                "emotion_intensity": entry.emotion_intensity,
                "entities": entry.entities or [],
                "themes": entry.themes or [],
                "entry_type": entry.entry_type
            })
        
        return {"entries": entries_data}
        
    except Exception as e:
        logger.error(f"Error getting diary entries: {e}")
        raise HTTPException(status_code=500, detail="Failed to get diary entries")