# memory_manager.py
# This agent is responsible for storing and retrieving memories from the vector database.

from typing import List, Dict, Any, Optional
import logging
from datetime import datetime, timedelta
from services.vector_service import vector_service
from services.gemini_service import gemini_service

# --- Logging Configuration ---
logger = logging.getLogger(__name__)

# --- Memory Manager Agent Class ---
class MemoryManagerAgent:
    """
    The MemoryManagerAgent handles the long-term memory of the application.
    It stores journal entries as vectors and retrieves them based on semantic similarity.
    """
    
    def __init__(self):
        """
        Initializes the MemoryManagerAgent.
        """
        self.name = "MemoryManager"
        
    async def store_memory(
        self,
        entry_id: str,
        content: str,
        emotion_data: Dict[str, Any],
        user_id: str
    ) -> bool:
        """
        Stores a new diary entry as a memory in the vector database.

        Args:
            entry_id: The unique ID of the journal entry.
            content: The text content of the journal entry.
            emotion_data: The emotional analysis of the content.
            user_id: The ID of the user.

        Returns:
            True if the memory was stored successfully, False otherwise.
        """
        try:
            logger.debug(f"MemoryManager: Storing memory for entry_id: {entry_id}, user_id: {user_id}")
            
            # Generate a vector embedding for the content to enable semantic search.
            embedding = await gemini_service.generate_embedding(content, task_type="retrieval_document")
            logger.debug(f"MemoryManager: Embedding generated. Length: {len(embedding)}")
            
            # Prepare the metadata to be stored alongside the vector.
            metadata = {
                "user_id": user_id,
                "entry_date": datetime.now().isoformat(),
                "primary_emotion": emotion_data.get("primary_emotion"),
                "emotion_category": emotion_data.get("emotion_category"),
                "emotion_intensity": emotion_data.get("intensity"),
                "entities": emotion_data.get("entities", []),
                "themes": emotion_data.get("themes", []),
                "entry_type": emotion_data.get("entry_type", "journal"),
                "word_count": emotion_data.get("word_count", 0)
            }
            
            # Add the entry to the vector database.
            success = await vector_service.add_diary_entry(
                entry_id=entry_id,
                content=content,
                embedding=embedding,
                metadata=metadata
            )
            
            if success:
                logger.debug(f"MemoryManager: Memory stored successfully: {entry_id}")
                return True
            else:
                logger.debug(f"MemoryManager: Failed to store memory: {entry_id}")
                return False
                
        except Exception as e:
            logger.error(f"Error storing memory: {e}")
            return False
    
    async def retrieve_relevant_memories(
        self,
        query_text: str,
        user_id: str,
        emotion_context: Dict[str, Any],
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieves memories that are semantically relevant to the current conversation.

        Args:
            query_text: The user's message to use as a search query.
            user_id: The ID of the user.
            emotion_context: The emotional context of the query.
            max_results: The maximum number of memories to retrieve.

        Returns:
            A list of relevant memories, sorted by similarity.
        """
        try:
            logger.debug(f"MemoryManager: Retrieving memories for query: {query_text[:50]}..., user_id: {user_id}")
            
            # Generate an embedding for the query text.
            query_embedding = await gemini_service.generate_embedding(query_text, task_type="retrieval_query")
            logger.debug(f"MemoryManager: Query embedding generated. Length: {len(query_embedding)}")
            
            # Search for similar memories in the vector database.
            memories = await vector_service.search_similar_memories(
                query_text=query_text,
                query_embedding=query_embedding,
                user_id=user_id,
                n_results=max_results
            )
            
            logger.debug(f"MemoryManager: Retrieved {len(memories)} relevant memories for user {user_id}")
            return memories[:max_results]
            
        except Exception as e:
            logger.error(f"Error retrieving memories: {e}")
            return []

# --- Singleton Instance ---
# Create a single, globally accessible instance of the MemoryManagerAgent.
memory_manager = MemoryManagerAgent()