# chat.py
# This file defines the API routes for handling chat-related functionalities.

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uuid
import logging
from datetime import datetime

# --- Application-Specific Imports ---
from database import get_db
from agents.emotional_analyzer import emotion_analyzer
from agents.memory_manager import memory_manager
from agents.conversation_agent import conversation_agent
from services.redis_service import redis_service
from models import User, JournalEntry, ConversationHistory, ChatSession

from sqlalchemy import cast, String

# --- Logging and Router Configuration ---
logger = logging.getLogger(__name__)
chat_router = APIRouter()

# --- Pydantic Models for Request and Response ---
# These models define the data structures for API requests and responses,
# providing data validation and serialization.

class ChatMessage(BaseModel):
    message: str
    user_id: uuid.UUID
    session_id: uuid.UUID

class ChatResponse(BaseModel):
    response: str
    session_id: uuid.UUID
    emotion_analysis: Dict[str, Any]
    referenced_memories: List[Dict[str, Any]]

class CreateChatSessionRequest(BaseModel):
    user_id: uuid.UUID
    title: Optional[str] = None

class UserCreateRequest(BaseModel):
    user_id: uuid.UUID
    username: Optional[str] = None

class ChatSessionResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    start_time: datetime
    last_message_at: datetime

    class Config:
        from_attributes = True

# --- API Endpoints ---

@chat_router.post("/users")
async def create_or_get_user(
    request: UserCreateRequest,
    db: Session = Depends(get_db)
):
    """
    Creates a new user or retrieves an existing one based on the provided user ID.
    """
    try:
        user = db.query(User).filter(User.id == request.user_id).first()
        if user:
            logger.info(f"User {request.user_id} already exists.")
            # Update the username if a new one is provided.
            if request.username and request.username != user.username:
                user.username = request.username
                db.commit()
            return user
        
        # Create a new user if one doesn't exist.
        new_user = User(
            id=request.user_id,
            username=request.username or f"Anonymous User {str(request.user_id)[:8]}"
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        logger.info(f"Created new user: {new_user.id}")
        return new_user
    except Exception as e:
        logger.error(f"Error creating or getting user: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create or get user")

@chat_router.post("/sessions", response_model=ChatSessionResponse)
async def create_chat_session(
    request: CreateChatSessionRequest,
    db: Session = Depends(get_db)
):
    """
    Creates a new chat session for a user.
    """
    try:
        title = request.title or f"Chat from {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}"
        
        new_session = ChatSession(
            user_id=request.user_id,
            title=title
        )
        db.add(new_session)
        db.commit()
        db.refresh(new_session)
        
        return new_session
    except Exception as e:
        logger.error(f"Error creating chat session: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create chat session")

@chat_router.get("/sessions/{user_id}", response_model=List[ChatSessionResponse])
async def get_chat_sessions(
    user_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    """
    Retrieves all chat sessions for a specific user.
    """
    try:
        sessions = db.query(ChatSession).filter(ChatSession.user_id == user_id).order_by(ChatSession.last_message_at.desc()).all()
        return sessions
    except Exception as e:
        logger.error(f"Error getting chat sessions: {e}")
        raise HTTPException(status_code=500, detail="Failed to get chat sessions")

async def _process_and_store_journal_entry(
    user_id: uuid.UUID,
    message_content: str,
    emotion_data: Dict[str, Any],
    db: Session
):
    """
    A helper function to create and store a journal entry and its corresponding memory in the vector database.
    This function is designed to be run as a background task.
    """
    try:
        entry = JournalEntry(
            user_id=user_id,
            content=message_content,
            primary_emotion=emotion_data.get("primary_emotion"),
            emotion_category=emotion_data.get("emotion_category"),
            emotion_intensity=emotion_data.get("intensity"),
            secondary_emotions=emotion_data.get("secondary_emotions", []),
            entities=emotion_data.get("entities", []),
            themes=emotion_data.get("themes", []),
            word_count=emotion_data.get("word_count", 0),
            entry_type=emotion_data.get("entry_type", "journal")
        )
        
        db.add(entry)
        db.commit()
        db.refresh(entry)
        logger.debug(f"Journal entry {entry.id} created for user {user_id}")
        
        # Store the entry in the vector database for semantic search.
        await memory_manager.store_memory(
            str(entry.id),
            message_content,
            emotion_data,
            str(user_id)
        )
        logger.debug(f"Memory stored for journal entry {entry.id}")
        
    except Exception as e:
        logger.error(f"Error processing and storing journal entry: {e}")
        db.rollback()

@chat_router.post("/message", response_model=ChatResponse)
async def send_message(
    chat_data: ChatMessage,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    The main endpoint for sending a message to the AI diary friend.
    This endpoint orchestrates the entire process of analyzing the message, retrieving memories,
    generating a response, and storing the conversation.
    """
    try:
        logger.debug(f"Processing message for user {chat_data.user_id} in session {chat_data.session_id}")
        session = db.query(ChatSession).filter(ChatSession.id == chat_data.session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found")

        # Analyze the emotional content of the user's message.
        emotion_data = await emotion_analyzer.analyze_entry(chat_data.message)
        logger.debug(f"Emotion analysis complete: {emotion_data.get('primary_emotion')}")
        
        # Store the user's message as a journal entry in the background.
        background_tasks.add_task(
            _process_and_store_journal_entry,
            chat_data.user_id,
            chat_data.message,
            emotion_data,
            db
        )

        # Retrieve relevant memories from the vector database.
        relevant_memories = await memory_manager.retrieve_relevant_memories(
            query_text=chat_data.message,
            user_id=str(chat_data.user_id),
            emotion_context=emotion_data,
            max_results=3
        )
        logger.debug(f"Retrieved {len(relevant_memories)} relevant memories.")
        
        # Generate a conversational response.
        response = await conversation_agent.generate_response(
            user_message=chat_data.message,
            user_id=str(chat_data.user_id),
            session_id=str(chat_data.session_id),
            emotion_context=emotion_data,
            relevant_memories=relevant_memories
        )
        logger.debug(f"Response generated: {response[:50]}...")
        
        # Store the conversation history in the database in the background.
        background_tasks.add_task(
            store_conversation_in_db,
            chat_data.user_id,
            chat_data.session_id,
            chat_data.message,
            response,
            emotion_data,
            db
        )
        
        # Update the session's last message timestamp.
        session.last_message_at = datetime.utcnow()
        db.commit()
        logger.debug(f"Session last message time updated.")

        return ChatResponse(
            response=response,
            session_id=chat_data.session_id,
            emotion_analysis=emotion_data,
            referenced_memories=relevant_memories
        )
        
    except Exception as e:
        logger.error(f"Error in chat message: {e}")
        raise HTTPException(status_code=500, detail="Failed to process message")

@chat_router.get("/history/{session_id}")
async def get_chat_history(
    session_id: uuid.UUID,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Retrieves the conversation history for a specific chat session.
    """
    try:
        messages = db.query(ConversationHistory).filter(cast(ConversationHistory.session_id, String) == str(session_id)).order_by(ConversationHistory.timestamp.asc()).limit(limit).all()
        
        history = [{
            "message_type": msg.message_type,
            "content": msg.content,
            "timestamp": msg.timestamp.isoformat(),
            "emotional_context": msg.emotional_context
        } for msg in messages]

        return {"history": history}
        
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        raise HTTPException(status_code=500, detail="Failed to get chat history")

async def store_conversation_in_db(
    user_id: uuid.UUID,
    session_id: uuid.UUID,
    user_message: str,
    ai_response: str,
    emotion_data: Dict[str, Any],
    db: Session
):
    """
    A background task to store the conversation history in the database.
    """
    try:
        # Store the user's message.
        user_conv = ConversationHistory(
            user_id=user_id,
            session_id=session_id,
            message_type="user",
            content=user_message,
            emotional_context=emotion_data,
            message_length=len(user_message)
        )
        db.add(user_conv)
        
        # Store the AI's response.
        ai_conv = ConversationHistory(
            user_id=user_id,
            session_id=session_id,
            message_type="assistant",
            content=ai_response,
            emotional_context=emotion_data,
            message_length=len(ai_response)
        )
        db.add(ai_conv)
        
        db.commit()
        
    except Exception as e:
        logger.error(f"Error storing conversation in DB: {e}")
        db.rollback()