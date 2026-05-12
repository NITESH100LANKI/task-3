import os
from typing import List, Optional
import yaml
from pydantic import BaseModel, Field
from src.models.headline import SourceConfig

class AppSettings(BaseModel):
    name: str
    version: str
    log_level: str

class ScrapingSettings(BaseModel):
    concurrency: int
    timeout: int
    user_agent: str
    retries: int
    rate_limit: float

class ExportSettings(BaseModel):
    output_dir: str
    formats: List[str]
    compress: bool

class AISettings(BaseModel):
    sentiment_enabled: bool
    summarization_enabled: bool

class Config(BaseModel):
    app: AppSettings
    scraping: ScrapingSettings
    sources: List[SourceConfig]
    export: ExportSettings
    ai: AISettings

def load_config(config_path: str = "config.yaml") -> Config:
    """
    Load and validate configuration from a YAML file.
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(config_path, "r") as f:
        config_data = yaml.safe_load(f)
    
    return Config(**config_data)

# Singleton instance
settings = load_config()
