# models.py
# Defines the SQLAlchemy ORM models for the application's database schema.

from sqlalchemy import Column, Integer, String, DateTime, Text, Float, JSON, ForeignKey, Index, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

# --- Base Model ---
# The base class for all ORM models.
Base = declarative_base()

# --- User Model ---
class User(Base):
    """
    Represents a user of the application.
    """
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    timezone = Column(String(50), default="UTC")
    preferences = Column(JSON, default={})  # Stores user-specific preferences.
    
    # --- Relationships ---
    # Define one-to-many relationships with other models.
    journal_entries = relationship("JournalEntry", back_populates="user")
    emotional_patterns = relationship("EmotionalPattern", back_populates="user")
    key_events = relationship("KeyEvent", back_populates="user")
    user_insights = relationship("UserInsight", back_populates="user")
    chat_sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")

# --- Chat Session Model ---
class ChatSession(Base):
    """
    Represents a single chat session between a user and the AI.
    """
    __tablename__ = "chat_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    title = Column(String(100), nullable=False)
    start_time = Column(DateTime, default=datetime.utcnow)
    last_message_at = Column(DateTime, default=datetime.utcnow)
    
    # --- Relationships ---
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ConversationHistory", back_populates="session", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('ix_chat_session_user_id', 'user_id'),
    )

# --- Journal Entry Model ---
class JournalEntry(Base):
    """
    Represents a single journal entry made by a user.
    """
    __tablename__ = "journal_entries"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # --- Entry Content ---
    content = Column(Text, nullable=False)
    entry_date = Column(DateTime, default=datetime.utcnow, index=True)
    
    # --- Emotion Analysis ---
    # Stores the results of the emotion analysis performed on the entry.
    primary_emotion = Column(String(50), index=True)
    emotion_category = Column(String(20), index=True)
    emotion_intensity = Column(Integer)  # A scale from 1 to 10.
    secondary_emotions = Column(JSON, default=[])
    
    # --- Extracted Entities ---
    # Stores entities (people, places, events) and themes extracted from the content.
    entities = Column(JSON, default=[])
    themes = Column(JSON, default=[])
    
    # --- Metadata ---
    word_count = Column(Integer)
    entry_type = Column(String(20), default="general")  # e.g., journal, vent, celebration, reflection
    mood_before = Column(String(50))
    mood_after = Column(String(50))
    
    # --- Vector DB Reference ---
    vector_id = Column(String(100), unique=True)  # The ID of the entry in the vector database.
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # --- Relationships ---
    user = relationship("User", back_populates="journal_entries")
    
    # --- Indexes ---
    # Define composite indexes to optimize common query patterns.
    __table_args__ = (
        Index('ix_journal_user_date', 'user_id', 'entry_date'),
        Index('ix_journal_emotion', 'user_id', 'primary_emotion'),
        Index('ix_journal_intensity', 'user_id', 'emotion_intensity'),
        Index('ix_journal_category', 'user_id', 'emotion_category'),
    )

# --- Emotional Pattern Model ---
class EmotionalPattern(Base):
    """
    Stores aggregated emotional patterns over different time periods.
    """
    __tablename__ = "emotional_patterns"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # --- Time Period ---
    period = Column(String(20), nullable=False)  # e.g., daily, weekly, monthly, yearly
    start_date = Column(DateTime, nullable=False, index=True)
    end_date = Column(DateTime, nullable=False, index=True)
    
    # --- Pattern Data ---
    dominant_emotions = Column(JSON)  # A dictionary of emotions and their counts or percentages.
    avg_intensity = Column(Float)
    emotion_volatility = Column(Float)  # A measure of how much emotions fluctuate.
    trend_direction = Column(String(20))  # e.g., improving, declining, stable
    
    # --- Insights ---
    key_triggers = Column(JSON, default=[])
    coping_strategies = Column(JSON, default=[])
    growth_areas = Column(JSON, default=[])
    
    # --- Metrics ---
    total_entries = Column(Integer)
    positive_ratio = Column(Float)
    negative_ratio = Column(Float)
    
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    # --- Relationships ---
    user = relationship("User", back_populates="emotional_patterns")
    
    __table_args__ = (
        Index('ix_patterns_user_period', 'user_id', 'period'),
        Index('ix_patterns_dates', 'user_id', 'start_date', 'end_date'),
    )

# --- Key Event Model ---
class KeyEvent(Base):
    """
    Represents a significant life event identified from journal entries.
    """
    __tablename__ = "key_events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # --- Event Details ---
    date = Column(DateTime, nullable=False, index=True)
    description = Column(Text, nullable=False)
    emotional_impact = Column(String(20))  # e.g., positive, negative, mixed
    intensity_score = Column(Integer)  # A scale from 1 to 10 indicating significance.
    
    # --- Event Classification ---
    event_type = Column(String(50))  # e.g., relationship, work, family, health, achievement
    event_category = Column(String(20))  # e.g., milestone, crisis, breakthrough, loss
    
    # --- Related Data ---
    related_entries = Column(JSON, default=[])  # A list of related journal entry IDs.
    related_people = Column(JSON, default=[])
    related_themes = Column(JSON, default=[])
    
    # --- Follow-up Tracking ---
    resolution_status = Column(String(20), default="ongoing")  # e.g., resolved, ongoing, recurring
    lessons_learned = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # --- Relationships ---
    user = relationship("User", back_populates="key_events")
    
    __table_args__ = (
        Index('ix_events_user_date', 'user_id', 'date'),
        Index('ix_events_impact', 'user_id', 'emotional_impact'),
        Index('ix_events_intensity', 'user_id', 'intensity_score'),
    )

# --- User Insight Model ---
class UserInsight(Base):
    """
    Stores AI-generated insights for the user.
    """
    __tablename__ = "user_insights"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # --- Insight Details ---
    insight_type = Column(String(50), nullable=False)  # e.g., growth, pattern, suggestion, celebration
    content = Column(Text, nullable=False)
    confidence_score = Column(Float, default=0.8)  # The AI's confidence in the insight.
    
    # --- Metadata ---
    generated_date = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)  # Some insights may become outdated over time.
    is_read = Column(Boolean, default=False)
    user_feedback = Column(String(20))  # e.g., helpful, not_helpful, neutral
    
    # --- Context ---
    # Store the IDs of the entries and patterns that were used to generate the insight.
    based_on_entries = Column(JSON, default=[])
    based_on_patterns = Column(JSON, default=[])
    tags = Column(JSON, default=[])
    
    # --- Relationships ---
    user = relationship("User", back_populates="user_insights")
    
    __table_args__ = (
        Index('ix_insights_user_type', 'user_id', 'insight_type'),
        Index('ix_insights_date', 'user_id', 'generated_date'),
    )

# --- Conversation History Model ---
class ConversationHistory(Base):
    """
    Logs the conversation history for each chat session.
    """
    __tablename__ = "conversation_history"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # --- Message Details ---
    message_type = Column(String(20), nullable=False)  # e.g., user, assistant
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # --- Context ---
    session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id"), nullable=False)
    emotional_context = Column(JSON)  # The emotional context at the time of the message.
    referenced_memories = Column(JSON, default=[])  # A list of memory IDs referenced in the message.
    
    # --- Metadata ---
    message_length = Column(Integer)
    response_time_ms = Column(Integer)  # For assistant messages, the time taken to generate the response.
    
    # --- Relationships ---
    session = relationship("ChatSession", back_populates="messages")
    
    __table_args__ = (
        Index('ix_conversation_user_session', 'user_id', 'session_id'),
        Index('ix_conversation_timestamp', 'user_id', 'timestamp'),
    )

# --- Log Model ---
class Log(Base):
    """
    Stores application logs in the database.
    """
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    level = Column(String(50))
    message = Column(Text)
    user_id = Column(String(100), nullable=True)
    agent_name = Column(String(100), nullable=True)
