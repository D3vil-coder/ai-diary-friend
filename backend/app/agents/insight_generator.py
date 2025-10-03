# insight_generator.py
# This agent is responsible for generating personalized insights from the user's journal entries.

from typing import List, Dict, Any
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from services.gemini_service import gemini_service
import json

# --- Logging Configuration ---
logger = logging.getLogger(__name__)

# --- Insight Generator Agent Class ---
class InsightGeneratorAgent:
    """
    The InsightGeneratorAgent analyzes journal entries over various time periods
    to identify patterns, trends, and significant events, creating actionable and empathetic insights.
    """
    
    def __init__(self):
        """
        Initializes the InsightGeneratorAgent.
        """
        self.name = "InsightGenerator"
        
    async def generate_weekly_insights(
        self,
        user_id: str,
        db: Session
    ) -> List[Dict[str, Any]]:
        """
        Generates emotional insights based on the last week of journal entries.

        Args:
            user_id: The ID of the user.
            db: The database session.

        Returns:
            A list of dictionaries, each representing a generated insight.
        """
        from models import JournalEntry  # Import here to avoid circular dependency issues.

        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=7)

            # Fetch all journal entries for the user from the last week.
            entries = db.query(JournalEntry).filter(
                JournalEntry.user_id == user_id,
                JournalEntry.entry_date >= start_date,
                JournalEntry.entry_date <= end_date
            ).order_by(JournalEntry.entry_date.asc()).all()

            if not entries:
                logger.info(f"No journal entries found for user {user_id} in the last week. Returning fallback insight.")
                return self._get_fallback_insights("weekly")

            # Prepare the journal content for the Gemini prompt.
            journal_content = "\n\n".join([
                f"Date: {entry.entry_date.strftime('%Y-%m-%d %H:%M')}\nEmotion: {entry.primary_emotion} (Intensity: {entry.emotion_intensity})\nContent: {entry.content}"
                for entry in entries
            ])

            # Create a detailed prompt for the Gemini service.
            prompt = self._create_prompt(user_id, journal_content, "last week")
            
            logger.debug(f"Sending prompt to Gemini for weekly insights for user {user_id}:\n{prompt[:500]}...")
            
            gemini_response = await gemini_service.generate_content(prompt)
            
            logger.debug(f"Received Gemini response: {gemini_response}")

            # Parse the JSON response from Gemini.
            insights = self._parse_gemini_response(gemini_response, "weekly")

            logger.info(f"Generated {len(insights)} weekly insights for user {user_id}")
            return insights
            
        except Exception as e:
            logger.error(f"Error generating weekly insights: {e}", exc_info=True)
            return self._get_fallback_insights("weekly")
    
    async def generate_monthly_insights(
        self,
        user_id: str,
        db: Session
    ) -> List[Dict[str, Any]]:
        """
        Generates emotional insights based on the last month of journal entries.
        """
        from models import JournalEntry

        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=30)

            entries = db.query(JournalEntry).filter(
                JournalEntry.user_id == user_id,
                JournalEntry.entry_date >= start_date,
                JournalEntry.entry_date <= end_date
            ).order_by(JournalEntry.entry_date.asc()).all()

            if not entries:
                logger.info(f"No journal entries found for user {user_id} in the last month. Returning fallback insight.")
                return self._get_fallback_insights("monthly")

            journal_content = "\n\n".join([
                f"Date: {entry.entry_date.strftime('%Y-%m-%d %H:%M')}\nEmotion: {entry.primary_emotion} (Intensity: {entry.emotion_intensity})\nContent: {entry.content}"
                for entry in entries
            ])

            prompt = self._create_prompt(user_id, journal_content, "last month")
            
            logger.debug(f"Sending prompt to Gemini for monthly insights for user {user_id}:\n{prompt[:500]}...")
            
            gemini_response = await gemini_service.generate_content(prompt)
            
            logger.debug(f"Received Gemini response: {gemini_response}")

            insights = self._parse_gemini_response(gemini_response, "monthly")

            logger.info(f"Generated {len(insights)} monthly insights for user {user_id}")
            return insights
            
        except Exception as e:
            logger.error(f"Error generating monthly insights: {e}", exc_info=True)
            return self._get_fallback_insights("monthly")

    async def generate_all_time_insights(
        self,
        user_id: str,
        db: Session
    ) -> List[Dict[str, Any]]:
        """
        Generates emotional insights based on all of the user's journal entries.
        """
        from models import JournalEntry

        try:
            entries = db.query(JournalEntry).filter(
                JournalEntry.user_id == user_id
            ).order_by(JournalEntry.entry_date.asc()).all()

            if not entries:
                logger.info(f"No journal entries found for user {user_id}. Returning fallback insight.")
                return self._get_fallback_insights("all-time")

            journal_content = "\n\n".join([
                f"Date: {entry.entry_date.strftime('%Y-%m-%d %H:%M')}\nEmotion: {entry.primary_emotion} (Intensity: {entry.emotion_intensity})\nContent: {entry.content}"
                for entry in entries
            ])

            prompt = self._create_prompt(user_id, journal_content, "entire history")
            
            logger.info(f"Sending prompt to Gemini for all-time insights for user {user_id}")
            
            gemini_response = await gemini_service.generate_content(prompt)
            
            logger.info(f"Received Gemini response for user {user_id}")

            insights = self._parse_gemini_response(gemini_response, "all-time")

            logger.info(f"Generated {len(insights)} all-time insights for user {user_id}")
            return insights
            
        except Exception as e:
            logger.error(f"Error generating all-time insights: {e}", exc_info=True)
            return self._get_fallback_insights("all-time")

    async def generate_custom_range_insights(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime,
        db: Session
    ) -> List[Dict[str, Any]]:
        """
        Generates emotional insights for a custom date range.
        """
        from models import JournalEntry

        try:
            entries = db.query(JournalEntry).filter(
                JournalEntry.user_id == user_id,
                JournalEntry.entry_date >= start_date,
                JournalEntry.entry_date <= end_date
            ).order_by(JournalEntry.entry_date.asc()).all()

            if not entries:
                logger.info(f"No journal entries found for user {user_id} in the specified range. Returning fallback insight.")
                return self._get_fallback_insights("custom")

            journal_content = "\n\n".join([
                f"Date: {entry.entry_date.strftime('%Y-%m-%d %H:%M')}\nEmotion: {entry.primary_emotion} (Intensity: {entry.emotion_intensity})\nContent: {entry.content}"
                for entry in entries
            ])

            prompt = self._create_prompt(user_id, journal_content, f"from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
            
            logger.info(f"Sending prompt to Gemini for custom range insights for user {user_id}")
            
            gemini_response = await gemini_service.generate_content(prompt)
            
            logger.info(f"Received Gemini response for user {user_id}")

            insights = self._parse_gemini_response(gemini_response, "custom")

            logger.info(f"Generated {len(insights)} custom range insights for user {user_id}")
            return insights
            
        except Exception as e:
            logger.error(f"Error generating custom range insights: {e}", exc_info=True)
            return self._get_fallback_insights("custom")
    
    def _create_prompt(self, user_id: str, journal_content: str, time_period: str) -> str:
        """
        Creates a standardized prompt for the Gemini service to generate insights.
        """
        return f"""
        Analyze the following journal entries for the user (ID: {user_id}) from the {time_period}.
        Identify key emotional patterns, recurring themes, significant events, and overall emotional trends.
        Provide a concise, empathetic, and actionable insight.
        The insight should be structured as a JSON object with the following keys:
        - type: (e.g., "growth", "challenge", "pattern", "suggestion", "reflection")
        - title: A short, engaging title for the insight.
        - content: The main insight, empathetic and actionable.
        - confidence: A float between 0.0 and 1.0 indicating confidence in the insight.
        - actionable: Boolean, true if the insight suggests a clear action.
        - tags: A list of relevant keywords (e.g., "stress", "joy", "work", "relationships").

        Journal Entries:
        {journal_content}

        Example JSON response:
        ```json
        {{
            "type": "pattern",
            "title": "Recognizing Stress Triggers",
            "content": "You've noticed a pattern of increased stress on Mondays. Consider planning relaxing activities for Sunday evenings to ease into the week. 🧘‍♀️",
            "confidence": 0.9,
            "actionable": true,
            "tags": ["stress", "work", "pattern"]
        }}
        ```
        """

    def _parse_gemini_response(self, gemini_response: str, period: str) -> List[Dict[str, Any]]:
        """
        Parses the JSON response from the Gemini service and validates its structure.
        """
        try:
            # Extract the JSON from the response, accounting for markdown code blocks.
            json_str = gemini_response.strip().replace('```json', '').replace('```', '')
            insight = json.loads(json_str)
            
            # Validate the basic structure of the received insight.
            if not all(k in insight for k in ["type", "title", "content", "confidence", "actionable", "tags"]):
                raise ValueError("Missing required keys in Gemini response.")
            
            return [insight]  # Wrap the insight in a list as expected by the return type.
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"Failed to parse Gemini response for {period} insights: {e}. Response: {gemini_response}")
            return self._get_fallback_insights(period)

    def _get_fallback_insights(self, period: str) -> List[Dict[str, Any]]:
        """
        Generates a generic, encouraging fallback insight if the primary service fails.
        """
        return [{
            "type": "general",
            "title": f"{period.title()} Update",
            "content": "You're doing great at checking in with yourself through journaling 💪",
            "confidence": 0.8,
            "actionable": False,
            "tags": ["encouragement"]
        }]

# --- Singleton Instance ---
# Create a single, globally accessible instance of the InsightGeneratorAgent.
insight_generator = InsightGeneratorAgent()