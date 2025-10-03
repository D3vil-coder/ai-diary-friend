# emotional_analyzer.py
# This agent is responsible for analyzing the emotional content of diary entries.

from typing import Dict, Any, List
import logging
from services.gemini_service import gemini_service
from utils.emotions import get_primary_emotion, calculate_emotion_intensity, validate_emotion_data

# --- Logging Configuration ---
logger = logging.getLogger(__name__)

# --- Emotion Analyzer Agent Class ---
class EmotionAnalyzerAgent:
    """
    The EmotionAnalyzerAgent uses the Gemini service to perform a deep analysis
    of the user's text, extracting a wide range of emotional and contextual data.
    """
    
    def __init__(self):
        """
        Initializes the EmotionAnalyzerAgent.
        """
        self.name = "EmotionAnalyzer"
        
    async def analyze_entry(self, text: str, context: Dict = None) -> Dict[str, Any]:
        """
        Analyzes the emotional content of a given text entry.

        Args:
            text: The diary entry text to analyze.
            context: An optional dictionary of additional context to include in the analysis.

        Returns:
            A dictionary containing a comprehensive analysis of the entry's emotional content.
        """
        try:
            # Use the Gemini service for a detailed and nuanced emotion analysis.
            emotion_data = await gemini_service.analyze_emotion(text)
            
            # Augment the analysis with basic text metrics.
            emotion_data['word_count'] = len(text.split())
            emotion_data['text_length'] = len(text)
            
            # Merge any additional context provided.
            if context:
                emotion_data.update(context)
            
            logger.info(f"Emotion analysis completed: {emotion_data.get('primary_emotion', 'unknown')}")
            return emotion_data
                
        except Exception as e:
            logger.error(f"Error in emotion analysis: {e}")
            # If the Gemini service fails, use a simpler, rule-based fallback analysis.
            return self._get_fallback_analysis(text)
    
    def _get_fallback_analysis(self, text: str) -> Dict[str, Any]:
        """
        Provides a basic, rule-based emotion analysis if the primary service fails.
        This ensures that the application can still provide some level of emotional context.
        """
        primary_emotion, category = get_primary_emotion(text)
        intensity = calculate_emotion_intensity(text, primary_emotion)
        
        return {
            "primary_emotion": primary_emotion,
            "emotion_category": category.value if hasattr(category, 'value') else str(category),
            "intensity": intensity,
            "secondary_emotions": [],
            "entities": [],
            "themes": [],
            "triggers": [],
            "coping_mechanisms": [],
            "entry_type": "journal",
            "mood_indicators": {"before": "unknown", "after": "unknown"},
            "word_count": len(text.split()),
            "text_length": len(text)
        }

# --- Singleton Instance ---
# Create a single, globally accessible instance of the EmotionAnalyzerAgent.
emotion_analyzer = EmotionAnalyzerAgent()