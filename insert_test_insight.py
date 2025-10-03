import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid
import logging

# Add the app directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir / "backend" / "app"))

# Load environment variables
load_dotenv(current_dir / ".env")

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Import models and database setup
from models import Base, UserInsight, User
from database import engine, SessionLocal, create_tables

async def insert_and_retrieve_test_insight():
    logger.info("Starting test insight insertion and retrieval...")
    
    # Ensure tables exist
    create_tables() # This will create tables if they don't exist

    # Create a dummy user if not exists (UserInsight has a ForeignKey to User)
    test_user_id = uuid.UUID("8c5322bd-a1fe-4497-93bd-0b9fcd48afc9") # Use the same UUID as before
    
    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.id == test_user_id).first()
        if not existing_user:
            logger.info(f"Creating test user with ID: {test_user_id}")
            new_user = User(id=test_user_id, username=f"test_user_{test_user_id.hex[:8]}", email=f"test_{test_user_id.hex[:8]}@example.com")
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            logger.info(f"Test user created: {new_user.username}")
        else:
            logger.info(f"Test user with ID {test_user_id} already exists.")

        # Create a dummy insight
        test_insight_id = uuid.uuid4()
        test_insight = UserInsight(
            id=test_insight_id,
            user_id=test_user_id,
            insight_type="test_insight",
            content="This is a test insight inserted directly.",
            confidence_score=0.99,
            generated_date=datetime.utcnow(),
            tags=["test", "direct_insert"]
        )

        logger.debug(f"Attempting to add test insight: {test_insight}")
        db.add(test_insight)
        db.commit()
        db.refresh(test_insight)
        logger.info(f"Test insight successfully inserted with ID: {test_insight.id}")

        # Attempt to retrieve the insight
        retrieved_insight = db.query(UserInsight).filter(UserInsight.id == test_insight_id).first()
        if retrieved_insight:
            logger.info(f"Test insight retrieved successfully: {retrieved_insight.content}")
        else:
            logger.error("Failed to retrieve the test insight after insertion.")

        # Attempt to retrieve all insights for the test user
        all_insights = db.query(UserInsight).filter(UserInsight.user_id == test_user_id).all()
        logger.info(f"Total insights found for user {test_user_id}: {len(all_insights)}")
        for insight in all_insights:
            logger.info(f"  - Insight ID: {insight.id}, Content: {insight.content}")

    except Exception as e:
        db.rollback()
        logger.error(f"An error occurred during test insight operation: {e}", exc_info=True)
    finally:
        db.close()

if __name__ == "__main__":
    import asyncio
    asyncio.run(insert_and_retrieve_test_insight())
