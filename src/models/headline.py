from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl

class Headline(BaseModel):
    """
    Data model representing a single news headline.
    """
    title: str = Field(..., description="The title of the headline")
    url: HttpUrl = Field(..., description="The source URL of the article")
    source: str = Field(..., description="The name of the news source")
    category: Optional[str] = Field("General", description="News category if available")
    published_at: Optional[datetime] = Field(None, description="Timestamp of publication")
    sentiment_score: Optional[float] = Field(None, description="Sentiment score (-1 to 1)")
    sentiment_label: Optional[str] = Field(None, description="Sentiment label (Positive, Neutral, Negative)")
    summary: Optional[str] = Field(None, description="AI-generated or extracted summary")

    class Config:
        from_attributes = True

class SourceConfig(BaseModel):
    """
    Configuration for a news source.
    """
    name: str
    url: HttpUrl
    type: str = Field("rss", description="Type of source: rss, html, etc.")
    enabled: bool = True
