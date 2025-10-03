# conversation_agent.py
# This agent is responsible for generating conversational responses in a friendly, Gen-Z style.

from typing import List, Dict, Any
import logging
from services.gemini_service import gemini_service
from services.redis_service import redis_service

# --- Logging Configuration ---
logger = logging.getLogger(__name__)

# --- Conversation Agent Class ---
class ConversationAgent:
    """
    The ConversationAgent manages the flow of conversation, generating responses
    that are empathetic, context-aware, and tailored to the user's emotional state.
    """
    
    def __init__(self):
        """
        Initializes the ConversationAgent.
        """
        self.name = "ConversationAgent"
        
    async def generate_response(
        self,
        user_message: str,
        user_id: str,
        session_id: str,
        emotion_context: Dict[str, Any],
        relevant_memories: List[Dict[str, Any]] = None
    ) -> str:
        """
        Generates a friendly and empathetic response to the user's message.

        Args:
            user_message: The user's latest message.
            user_id: The ID of the user.
            session_id: The ID of the current chat session.
            emotion_context: A dictionary containing the emotional analysis of the user's message.
            relevant_memories: A list of relevant past journal entries to provide context.

        Returns:
            A string containing the AI-generated response.
        """
        try:
            # Retrieve recent conversation history from Redis to provide short-term context.
            conversation_history = await redis_service.get_conversation_history(
                user_id=user_id,
                session_id=session_id,
                limit=10
            )
            
            # Generate a response using the Gemini service, providing all available context.
            response = await gemini_service.generate_friend_response(
                user_message=user_message,
                conversation_history=conversation_history,
                relevant_memories=relevant_memories or [],
                emotion_context=emotion_context
            )
            
            # Store the current turn of the conversation in Redis for future context.
            await self._store_conversation_turn(
                user_id=user_id,
                session_id=session_id,
                user_message=user_message,
                ai_response=response,
                emotion_context=emotion_context
            )
            
            logger.info(f"Generated response for user {user_id}")
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            # If the Gemini service fails, provide a fallback response based on the emotion context.
            return self._get_fallback_response(emotion_context)
    
    async def _store_conversation_turn(
        self,
        user_id: str,
        session_id: str,
        user_message: str,
        ai_response: str,
        emotion_context: Dict[str, Any]
    ):
        """
        Stores a single turn of the conversation (user message and AI response) in Redis.
        """
        try:
            # Store the user's message.
            await redis_service.store_conversation_message(
                user_id=user_id,
                session_id=session_id,
                message={
                    "message_type": "user",
                    "content": user_message,
                    "emotional_context": emotion_context
                }
            )
            
            # Store the AI's response.
            await redis_service.store_conversation_message(
                user_id=user_id,
                session_id=session_id,
                message={
                    "message_type": "assistant",
                    "content": ai_response,
                    "emotional_context": emotion_context
                }
            )
            
        except Exception as e:
            logger.error(f"Error storing conversation: {e}")
    
    def _get_fallback_response(self, emotion_context: Dict[str, Any]) -> str:
        """
        Generates a simple, empathetic fallback response if the primary generation service fails.
        The response is chosen based on the emotional category of the user's message.
        """
        emotion_category = emotion_context.get("emotion_category", "neutral")
        
        if emotion_category == "negative":
            return "I'm here for you bestie 💕 That sounds really tough, and your feelings are totally valid."
        elif emotion_category == "positive":
            return "Yes bestie! I'm so happy for you! ✨ Tell me more about what's making you feel so good!"
        else:
            return "I hear you! Thanks for sharing that with me. What's been on your mind lately?"

# --- Singleton Instance ---
# Create a single, globally accessible instance of the ConversationAgent.
conversation_agent = ConversationAgent()