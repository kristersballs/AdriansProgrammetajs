"""
Application Configuration & Settings
"""

import logging
from typing import List, Dict

# ===== APP METADATA =====
APP_TITLE = "Personal News Aggregator & Summarizer"
APP_VERSION = "0.1.0"
APP_DESCRIPTION = "Fetch, extract, and summarize news articles from RSS feeds"

# ===== DEFAULT RSS FEEDS =====
DEFAULT_FEEDS: List[Dict[str, str]] = [
    {
        "name": "TechCrunch",
        "url": "http://feeds.techcrunch.com/TechCrunch/",
        "category": "Technology"
    },
    {
        "name": "BBC News",
        "url": "http://feeds.bbc.co.uk/news/rss.xml",
        "category": "General News"
    },
    {
        "name": "HackerNews",
        "url": "https://news.ycombinator.com/rss",
        "category": "Technology"
    }
]

# ===== SUMMARIZATION SETTINGS =====
SUMMARY_ALGORITHM = "lsa"  # Options: "lsa", "lexrank", "textrank"
DEFAULT_SUMMARY_SENTENCES = 3  # Number of sentences in summary
MIN_SUMMARY_SENTENCES = 1
MAX_SUMMARY_SENTENCES = 10

# ===== ARTICLE EXTRACTION SETTINGS =====
REQUEST_TIMEOUT = 15  # seconds
MAX_RETRIES = 3
LANGUAGE = "en"  # Default language for text processing

# ===== CACHING SETTINGS =====
CACHE_ENABLED = True
CACHE_EXPIRATION = 3600  # seconds (1 hour)

# ===== LOGGING CONFIGURATION =====
LOG_LEVEL = logging.INFO
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ===== UI SETTINGS =====
ITEMS_PER_PAGE = 10
MAX_ARTICLES_TO_DISPLAY = 50

# ===== DATA PATHS =====
DATA_DIR = "data"
FEEDS_FILE = f"{DATA_DIR}/feeds.json"
CACHE_DIR = f"{DATA_DIR}/cache"

def get_config() -> Dict:
    """Return configuration as a dictionary"""
    return {
        "app_title": APP_TITLE,
        "version": APP_VERSION,
        "description": APP_DESCRIPTION,
        "summary_algorithm": SUMMARY_ALGORITHM,
        "default_summary_sentences": DEFAULT_SUMMARY_SENTENCES,
        "timeout": REQUEST_TIMEOUT,
        "cache_enabled": CACHE_ENABLED
    }
