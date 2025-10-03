# helpers.py
# This file contains various utility functions to support the application.

import uuid
import re
from datetime import datetime
from typing import List

def generate_session_id() -> str:
    """
    Generates a unique, human-readable session ID.
    """
    return f"session_{uuid.uuid4().hex[:12]}"

def generate_entry_id() -> str:
    """
    Generates a unique ID for a journal entry.
    """
    return str(uuid.uuid4())

def format_datetime(dt: datetime) -> str:
    """
    Formats a datetime object into a standardized string format.
    """
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def clean_text(text: str) -> str:
    """
    Cleans and normalizes text by removing excessive whitespace and harmful characters.
    """
    text = re.sub(r'\s+', ' ', text.strip())
    text = re.sub(r'[<>]', '', text)
    return text

def extract_mentions(text: str) -> List[str]:
    """
    Extracts @mentions from a text.
    """
    return re.findall(r'@(\w+)', text)

def extract_hashtags(text: str) -> List[str]:
    """
    Extracts #hashtags from a text.
    """
    return re.findall(r'#(\w+)', text)

def validate_user_id(user_id: str) -> bool:
    """
    Validates the format of a user ID.
    """
    try:
        uuid.UUID(user_id)
        return True
    except ValueError:
        return False