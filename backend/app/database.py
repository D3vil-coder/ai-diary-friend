# database.py
# Handles all database connections, session management, and initialization.

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from config import settings
from models import Base
import logging
import psycopg2.extras

# --- Logging Configuration ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Database Engine and Session ---
# Create a new SQLAlchemy engine instance with a connection pool.
# The connection pool improves performance by reusing database connections.
engine = create_engine(
    settings.DATABASE_URL,  # The database connection URL from the application settings.
    poolclass=QueuePool,  # Use a queue-based connection pool.
    pool_size=10,  # The number of connections to keep open in the pool.
    max_overflow=20,  # The maximum number of connections to allow in addition to the pool_size.
    pool_pre_ping=True,  # Enable a "pre-ping" to check connection health before use.
    echo=False  # Set to True to log all SQL statements for debugging.
)

# Register the UUID adapter for the psycopg2 driver to handle UUID types correctly.
psycopg2.extras.register_uuid()

# Create a session factory to generate new database sessions.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# --- Database Initialization ---

def create_tables():
    """
    Creates all database tables defined in the models.
    This function is called during application startup to ensure the database schema is up to date.
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise

def get_db():
    """
    A dependency for FastAPI routes to get a database session.
    This function yields a new session for each request and ensures it is closed afterward.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """
    Initializes the database by creating tables and custom indexes.
    This function is designed to be called once at application startup.
    """
    try:
        # Create all tables defined in the models.
        create_tables()
        
        # Create custom indexes to optimize query performance.
        with engine.connect() as conn:
            # Composite index for filtering journal entries by user, emotion, and date.
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS ix_journal_entries_user_emotion_date 
                ON journal_entries(user_id, primary_emotion, entry_date DESC);
            """))
            
            # Index for querying emotional patterns by user, period, and date.
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS ix_emotional_patterns_user_period_date 
                ON emotional_patterns(user_id, period, start_date DESC);
            """))
            
            # Index for retrieving key events by user, intensity, and date.
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS ix_key_events_user_intensity_date 
                ON key_events(user_id, intensity_score DESC, date DESC);
            """))
            
            # Index for fetching user insights by user and date.
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS ix_user_insights_active 
                ON user_insights(user_id, generated_date DESC);
            """))

            # Index for querying chat sessions by user and last message time.
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS ix_chat_sessions_user_last_message 
                ON chat_sessions(user_id, last_message_at DESC);
            """))

            # Index for sorting logs by timestamp.
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS ix_logs_timestamp 
                ON logs(timestamp DESC);
            """))
            
            conn.commit()
            
        logger.info("Database initialization completed successfully")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise

# --- Database Health Check ---

def check_db_connection():
    """
    Checks if the database connection is alive and working.
    Returns True if the connection is successful, otherwise False.
    """
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            return result.fetchone()[0] == 1
    except Exception as e:
        logger.error(f"Database connection check failed: {e}")
        return False
