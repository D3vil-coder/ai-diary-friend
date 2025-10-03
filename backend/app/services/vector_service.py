# vector_service.py
# This service provides an interface for interacting with the ChromaDB vector database.

import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Optional, Any
import uuid
import logging
from datetime import datetime, timedelta
from config import settings

# --- Logging Configuration ---
logger = logging.getLogger(__name__)

# --- Vector Service Class ---
class VectorService:
    """
    A service class for managing the ChromaDB vector store, which is used for
    storing and retrieving diary entries based on semantic similarity.
    """
    def __init__(self):
        """
        Initializes the ChromaDB client and gets or creates the collection for diary memories.
        """
        logger.debug("VectorService: Initializing ChromaDB vector store.")
        try:
            self.client = chromadb.PersistentClient(
                path=settings.CHROMA_PERSIST_DIRECTORY,
                settings=ChromaSettings(
                    allow_reset=True,
                    is_persistent=True,
                    anonymized_telemetry=settings.ANONYMIZED_TELEMETRY
                )
            )
            
            self.collection = self.client.get_or_create_collection(
                name=settings.CHROMA_COLLECTION_NAME,
                metadata={
                    "hnsw:space": "cosine",
                    "description": "Diary entries with emotional context"
                }
            )
            logger.debug(f"VectorService: Collection {settings.CHROMA_COLLECTION_NAME} obtained/created.")
        except Exception as e:
            logger.error(f"Error initializing vector service: {e}")
            raise

    async def add_diary_entry(self, entry_id: str, content: str, embedding: List[float], metadata: Dict[str, Any]) -> bool:
        """
        Adds a diary entry to the vector database.
        """
        try:
            chroma_metadata = {
                "entry_id": str(entry_id),
                "date": metadata.get("entry_date", datetime.now().isoformat()),
                "primary_emotion": metadata.get("primary_emotion", "neutral"),
                "emotion_category": metadata.get("emotion_category", "neutral"),
                "emotion_intensity": int(metadata.get("emotion_intensity", 5)),
                "entry_type": metadata.get("entry_type", "general"),
                "word_count": int(metadata.get("word_count", 0)),
                "user_id": str(metadata.get("user_id", "")),
            }
            
            self.collection.add(
                ids=[entry_id],
                embeddings=[embedding],
                documents=[content],
                metadatas=[chroma_metadata]
            )
            logger.debug(f"VectorService: Added diary entry {entry_id} to vector database")
            return True
        except Exception as e:
            logger.error(f"Error adding diary entry to vector DB: {e}")
            return False

    async def search_similar_memories(self, query_text: str, query_embedding: List[float], user_id: str, filters: Optional[Dict] = None, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Searches for similar diary entries using semantic similarity.
        """
        try:
            where_clause = {"user_id": str(user_id)}
            if filters:
                # Add filters to the where clause if provided.
                pass
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                where=where_clause,
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            
            formatted_results = []
            if results["documents"] and results["documents"][0]:
                for i in range(len(results["documents"][0])):
                    formatted_results.append({
                        "content": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "similarity": 1 - results["distances"][0][i],  # Convert distance to similarity score.
                        "entry_id": results["metadatas"][0][i]["entry_id"]
                    })
            return formatted_results
        except Exception as e:
            logger.error(f"Error searching similar memories: {e}")
            return []

    async def get_collection_stats(self, user_id: str) -> Dict[str, Any]:
        """
        Gets statistics about the user's stored memories in the collection.
        """
        try:
            results = self.collection.query(
                query_texts=["stats"],
                where={"user_id": str(user_id)},
                n_results=10000,  # A large number to get all entries for the user.
                include=["metadatas"]
            )
            
            if not results["metadatas"] or not results["metadatas"][0]:
                return {"total_entries": 0}
            
            metadatas = results["metadatas"][0]
            total_entries = len(metadatas)
            
            # This is a simplified statistics calculation. For a production system, this might be done
            # more efficiently, perhaps with a separate analytics process.
            emotion_counts = {}
            for m in metadatas:
                emotion = m.get("primary_emotion", "neutral")
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            
            return {
                "total_entries": total_entries,
                "emotion_distribution": emotion_counts,
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {"total_entries": 0}

# --- Singleton Instance ---
vector_service = VectorService()
