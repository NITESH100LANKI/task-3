import logging
from typing import List
from textblob import TextBlob
from src.models.headline import Headline
from src.config.settings import settings

logger = logging.getLogger(__name__)

class AIService:
    """
    Provides AI-powered features like sentiment analysis and trend detection.
    """
    
    @staticmethod
    def analyze_sentiment(headlines: List[Headline]) -> List[Headline]:
        """
        Perform sentiment analysis on a list of headlines.
        """
        if not settings.ai.sentiment_enabled:
            return headlines

        logger.info(f"Analyzing sentiment for {len(headlines)} headlines...")
        
        for h in headlines:
            analysis = TextBlob(h.title)
            # Polarity: -1.0 (negative) to 1.0 (positive)
            h.sentiment_score = analysis.sentiment.polarity
            
            if h.sentiment_score > 0.1:
                h.sentiment_label = "Positive"
            elif h.sentiment_score < -0.1:
                h.sentiment_label = "Negative"
            else:
                h.sentiment_label = "Neutral"
                
        return headlines

    @staticmethod
    def detect_trends(headlines: List[Headline], top_n: int = 5) -> List[tuple]:
        """
        Basic keyword trend analysis.
        """
        from collections import Counter
        import re
        
        # Simple stop words list
        STOP_WORDS = {"the", "a", "to", "in", "is", "of", "and", "for", "on", "with", "as", "at"}
        
        all_text = " ".join([h.title.lower() for h in headlines])
        words = re.findall(r'\w+', all_text)
        filtered_words = [w for w in words if w not in STOP_WORDS and len(w) > 3]
        
        return Counter(filtered_words).most_common(top_n)
