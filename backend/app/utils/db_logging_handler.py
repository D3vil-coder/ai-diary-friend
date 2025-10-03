# db_logging_handler.py
# This file defines a custom logging handler to store logs in the database.

import logging
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Log
from datetime import datetime

# --- Custom Logging Handler Class ---
class DBLoggingHandler(logging.Handler):
    """
    A custom logging handler that writes log records to the database.
    This allows for persistent storage and easy querying of application logs.
    """
    def __init__(self):
        super().__init__()

    def emit(self, record):
        """
        This method is called for every log record.
        It creates a new database session, creates a log entry, and commits it.
        """
        db: Session = SessionLocal()
        try:
            log_entry = Log(
                timestamp=datetime.fromtimestamp(record.created),
                level=record.levelname,
                message=self.format(record),
                user_id=getattr(record, 'user_id', None),
                agent_name=getattr(record, 'agent_name', None)
            )
            db.add(log_entry)
            db.commit()
        except Exception as e:
            # If logging to the database fails, print an error to the console.
            print(f"Failed to log to database: {e}")
            db.rollback()
        finally:
            # Ensure the database session is always closed.
            db.close()