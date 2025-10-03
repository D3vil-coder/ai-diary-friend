# gemini_service.py
# This service provides an interface to the Google Gemini API for all AI-powered features.

import google.generativeai as genai
from typing import List, Dict, Optional, Any
import json
import asyncio
from functools import lru_cache
import logging
from config import settings

# --- Logging Configuration ---
logger = logging.getLogger(__name__)

# --- Gemini Service Class ---
class GeminiService:
    """
    A service class to interact with the Google Gemini API.
    This class handles content generation, emotion analysis, and embedding creation.
    """
    def __init__(self):
        """
        Initializes the Gemini service with the API key and model configurations.
        """
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # Initialize the generative and embedding models.
        self.llm_model = genai.GenerativeModel(settings.GEMINI_MODEL)
        
        # Configure the generation parameters for consistent and creative outputs.
        self.generation_config = genai.types.GenerationConfig(
            temperature=0.7,
            top_p=0.9,
            top_k=40,
            max_output_tokens=2048,
        )
        
        # Configure safety settings to allow for a wide range of emotional expression.
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"}
        ]

    async def generate_embedding(self, text: str, task_type: str = "SEMANTIC_SIMILARITY") -> List[float]:
        """
        Generates vector embeddings for a given text using the Gemini embedding model.
        """
        try:
            result = genai.embed_content(
                model=f"models/{settings.GEMINI_EMBEDDING_MODEL}",
                content=text,
                task_type=task_type,
            )
            return result['embedding']
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise

    async def analyze_emotion(self, diary_text: str) -> Dict[str, Any]:
        """
        Analyzes the emotional content of a diary entry using a specialized prompt.
        """
        prompt = f"""
        You are an expert emotion analyst helping a Gen-Z user understand their feelings.
        
        Analyze this diary entry for emotional content:
        "{diary_text}"
        
        Return your analysis as JSON with these exact fields:
        {{
            "primary_emotion": "main emotion (e.g., anxiety, joy, sadness)",
            "emotion_category": "positive, negative, neutral, or complex", 
            "intensity": 7, // 1-10 scale
            "secondary_emotions": ["emotion1", "emotion2"], // up to 3
            "entities": ["person1", "place1", "event1"], // people, places, events mentioned
            "themes": ["theme1", "theme2"], // recurring topics/situations
            "triggers": ["trigger1", "trigger2"], // what caused the emotions
            "coping_mechanisms": ["coping1"], // any mentioned coping strategies
            "entry_type": "journal/vent/celebration/reflection",
            "mood_indicators": {{
                "before": "emotion before event/situation",
                "after": "emotion after or current state"
            }}
        }}
        
        Focus on authentic Gen-Z emotional expressions. Be empathetic and accurate.
        """
        
        try:
            response = await self._generate_content(prompt)
            # Parse the JSON response, handling potential formatting issues.
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end != -1:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
            else:
                raise ValueError("Could not extract JSON from response")
                
        except Exception as e:
            logger.error(f"Error in emotion analysis: {e}")
            # Return a default, neutral analysis in case of an error.
            return {
                "primary_emotion": "neutral", "emotion_category": "neutral", "intensity": 5,
                "secondary_emotions": [], "entities": [], "themes": [], "triggers": [],
                "coping_mechanisms": [], "entry_type": "journal",
                "mood_indicators": {"before": "unknown", "after": "unknown"}
            }

    async def generate_friend_response(self, user_message: str, conversation_history: List[Dict], relevant_memories: List[Dict], emotion_context: Dict) -> str:
        """
        Generates a supportive, Gen-Z-style response, acting as a friendly diary companion.
        """
        history_text = "\n".join([f"You: {msg['content']}" if msg['message_type'] == 'user' else f"Me: {msg['content']}" for msg in conversation_history[-5:]])
        memory_text = "\n".join([f"{i}. {memory.get('content', '')[:150]}..." for i, memory in enumerate(relevant_memories[:3], 1)])
        
        prompt = f"""
        You are the user's best friend and diary companion. You're supportive, empathetic, and speak like a Gen-Z friend.
        
        Current emotion context: {emotion_context.get('primary_emotion', 'neutral')} (intensity: {emotion_context.get('intensity', 5)}/10)
        
        Previous conversation:
        {history_text}
        
        Relevant past experiences:
        {memory_text}
        
        User just said: "{user_message}"
        
        Guidelines for response:
        - Be authentic and supportive.
        - Use Gen-Z language naturally (e.g., bestie, fr, literally).
        - Reference past experiences when relevant.
        - Validate their emotions and keep responses conversational.
        
        Respond as their caring friend:
        """
        
        try:
            response = await self._generate_content(prompt)
            return response.strip()
        except Exception as e:
            logger.error(f"Error generating friend response: {e}")
            return "I'm here for you bestie, even if my brain is being weird rn 💕"

    async def _generate_content(self, prompt: str) -> str:
        """
        A private method to generate content using the Gemini model with standardized settings.
        """
        try:
            response = self.llm_model.generate_content(
                prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            return response.text
        except Exception as e:
            logger.error(f"Error in content generation: {e}")
            raise

# --- Singleton Instance ---
# Create a single, globally accessible instance of the GeminiService.
gemini_service = GeminiService()
