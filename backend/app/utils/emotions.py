# emotions.py
# This file defines the emotion taxonomy, Gen-Z slang mapping, and helper functions for emotion analysis.

from typing import Dict, List, Tuple
from enum import Enum
import re

# --- Emotion Categories ---
class EmotionCategory(Enum):
    """
    An enumeration for the broad categories of emotions.
    """
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    COMPLEX = "complex"

# --- Emotion Taxonomy ---
# A comprehensive taxonomy of emotions, categorized for analysis.
EMOTION_TAXONOMY = {
    EmotionCategory.POSITIVE: {
        'joy': ['happy', 'excited', 'cheerful', 'elated', 'euphoric'],
        'gratitude': ['thankful', 'blessed', 'appreciative', 'grateful'],
        'love': ['affection', 'adoration', 'crush', 'romantic', 'caring'],
        'pride': ['accomplished', 'confident', 'successful', 'achieved'],
        'relief': ['relaxed', 'calm', 'peaceful', 'unburdened'],
        'hope': ['optimistic', 'hopeful', 'positive', 'excited for future'],
        'contentment': ['satisfied', 'fulfilled', 'at peace', 'serene']
    },
    EmotionCategory.NEGATIVE: {
        'anxiety': ['worried', 'stressed', 'nervous', 'panicked', 'overwhelmed'],
        'sadness': ['depressed', 'melancholy', 'down', 'blue', 'heartbroken'],
        'anger': ['furious', 'irritated', 'annoyed', 'rage', 'frustrated'],
        'loneliness': ['isolated', 'alone', 'disconnected', 'left out'],
        'fear': ['scared', 'terrified', 'afraid', 'intimidated'],
        'shame': ['embarrassed', 'guilty', 'regretful', 'ashamed'],
        'jealousy': ['envious', 'resentful', 'bitter', 'possessive']
    },
    EmotionCategory.NEUTRAL: {
        'contemplation': ['thoughtful', 'reflective', 'pensive', 'wondering'],
        'curiosity': ['interested', 'intrigued', 'questioning'],
        'nostalgia': ['reminiscent', 'wistful', 'remembering'],
        'acceptance': ['resigned', 'okay with', 'understanding'],
        'indifference': ['meh', 'whatever', 'unbothered', 'neutral']
    },
    EmotionCategory.COMPLEX: {
        'bittersweet': ['happy but sad', 'mixed feelings', 'complicated'],
        'conflicted': ['torn', 'uncertain', 'confused about feelings'],
        'overwhelmed': ['too much', 'intense', 'flooded with emotions'],
        'ambivalent': ['unsure', 'mixed', 'both ways'],
        'vulnerable': ['exposed', 'raw', 'sensitive', 'open']
    }
}

# --- Gen-Z Emotion Mapping ---
# A dictionary to map common Gen-Z slang to standard emotions.
GENZ_EMOTION_MAPPING = {
    'slay': 'pride', 'vibes': 'contentment', 'blessed': 'gratitude', 'living': 'joy',
    'fire': 'excitement', 'iconic': 'pride', 'wholesome': 'love', 'sus': 'anxiety',
    'salty': 'anger', 'pressed': 'frustration', 'triggered': 'anger', 'lowkey sad': 'sadness',
    'highkey stressed': 'anxiety', 'dead inside': 'sadness', 'crying': 'sadness',
    'it hits different': 'bittersweet', 'im shook': 'overwhelmed', 'big mood': 'relatability',
    'i cannot': 'overwhelmed'
}

# --- Emotion Analysis Functions ---

def get_emotion_category(emotion: str) -> EmotionCategory:
    """
    Gets the category for a given emotion from the taxonomy.
    """
    for category, emotions in EMOTION_TAXONOMY.items():
        for primary_emotion, variants in emotions.items():
            if emotion.lower() in [primary_emotion] + variants:
                return category
    return EmotionCategory.NEUTRAL

def get_primary_emotion(emotion_text: str) -> Tuple[str, EmotionCategory]:
    """
    Extracts the primary emotion from a text, checking for Gen-Z slang first.
    """
    emotion_text_lower = emotion_text.lower()
    for slang, mapped_emotion in GENZ_EMOTION_MAPPING.items():
        if slang in emotion_text_lower:
            category = get_emotion_category(mapped_emotion)
            return mapped_emotion, category
    
    for category, emotions in EMOTION_TAXONOMY.items():
        for primary_emotion, variants in emotions.items():
            if any(variant in emotion_text_lower for variant in [primary_emotion] + variants):
                return primary_emotion, category
    
    return 'neutral', EmotionCategory.NEUTRAL

def calculate_emotion_intensity(text: str, base_emotion: str) -> int:
    """
    Calculates the emotional intensity of a text on a scale of 1-10.
    """
    intensity_words = {
        'slightly': 2, 'a bit': 2, 'somewhat': 2, 'kinda': 2, 'lowkey': 3, 'little': 2,
        'pretty': 5, 'quite': 5, 'fairly': 4, 'moderately': 4, 'really': 6, 'very': 6,
        'extremely': 8, 'super': 8, 'incredibly': 9, 'absolutely': 9, 'highkey': 8, 'so': 7,
        'totally': 8, 'completely': 9, 'literally': 8, 'actually': 7, 'genuinely': 8,
        'insanely': 10, 'ridiculously': 9
    }
    base_intensities = {EmotionCategory.POSITIVE: 6, EmotionCategory.NEGATIVE: 5, EmotionCategory.NEUTRAL: 3, EmotionCategory.COMPLEX: 7}
    
    category = get_emotion_category(base_emotion)
    base_score = base_intensities.get(category, 5)
    
    for word, intensity in intensity_words.items():
        if word in text.lower():
            base_score = max(base_score, intensity)
    
    if '!!!' in text or text.isupper():
        base_score = min(base_score + 2, 10)
    elif '!!' in text:
        base_score = min(base_score + 1, 10)
    
    if re.search(r'(.)\1{2,}', text.lower()):
        base_score = min(base_score + 1, 10)
    
    return max(1, min(base_score, 10))
