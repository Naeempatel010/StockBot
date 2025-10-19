"""
Configuration settings for the Stock Agent system.
"""
import os
from pathlib import Path
from typing import Optional
try:
    from dotenv import load_dotenv
    # Load environment variables
    load_dotenv()
except ImportError:
    # dotenv not installed, use system environment variables
    pass

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
AGENTS_DIR = PROJECT_ROOT / "agents"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
AGENTS_DIR.mkdir(exist_ok=True)

# API Keys
OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")

# Database configuration (for future use)
DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")
REDIS_URL: Optional[str] = os.getenv("REDIS_URL")

# Logging
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

# Data files
USER_PROFILES_FILE = DATA_DIR / "user_profiles.json"
PORTFOLIO_DATA_FILE = DATA_DIR / "portfolio_data.json"
SENTIMENT_DATA_FILE = DATA_DIR / "sentiment_data.json"

# Agent settings
DEFAULT_RISK_LEVELS = ["conservative", "moderate", "aggressive"]
DEFAULT_EXPERIENCE_LEVELS = ["beginner", "intermediate", "advanced"]
DEFAULT_INVESTMENT_GOALS = [
    "retirement", "wealth_building", "income_generation", 
    "capital_preservation", "speculation"
]
