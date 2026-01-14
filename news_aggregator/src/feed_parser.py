"""
RSS Feed Parsing Module
Handles fetching and parsing RSS feeds using feedparser
"""

import feedparser
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from src.utils import validate_url, parse_date, extract_domain

logger = logging.getLogger(__name__)


class FeedParser:
    """Parse and fetch RSS feeds"""
    
    def __init__(self, timeout: int = 15):
        """
        Initialize FeedParser.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        # Set timeout for feedparser
        feedparser._FeedParserMixin.resolve_relative_uris = True
    
    def validate_feed_url(self, url: str) -> Tuple[bool, Optional[str]]:
        """
        Validate if URL is properly formatted.
        
        Args:
            url: URL to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not url or not isinstance(url, str):
            return False, "URL must be a non-empty string"
        
        if not validate_url(url):
            return False, "Invalid URL format"
        
        return True, None
    
    def fetch_feed(self, feed_url: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Fetch and parse an RSS feed.
        
        Args:
            feed_url: URL of the RSS feed
            
        Returns:
            Tuple of (parsed_feed_dict, error_message)
        """
        # Validate URL
        is_valid, error = self.validate_feed_url(feed_url)
        if not is_valid:
            return None, error
        
        try:
            logger.info(f"Fetching feed from: {feed_url}")
            feed = feedparser.parse(feed_url)
            
            # Check for parsing errors
            if feed.bozo:
                logger.warning(f"Feed parsing warning: {feed.bozo_exception}")
            
            # Check if feed was successfully parsed
            if not feed.entries:
                return None, "No articles found in feed or invalid RSS format"
            
            logger.info(f"Successfully fetched feed with {len(feed.entries)} articles")
            return feed, None
        
        except Exception as e:
            error_msg = f"Error fetching feed: {str(e)}"
            logger.error(error_msg)
            return None, error_msg
    
    def extract_feed_info(self, feed) -> Dict:
        """
        Extract feed metadata.
        
        Args:
            feed: Parsed feed object from feedparser
            
        Returns:
            Dictionary with feed metadata
        """
        try:
            feed_dict = feed.feed
            return {
                "title": feed_dict.get("title", "Unknown Feed"),
                "description": feed_dict.get("description", ""),
                "link": feed_dict.get("link", ""),
                "language": feed_dict.get("language", "en"),
                "last_updated": feed_dict.get("updated", "Unknown"),
                "articles_count": len(feed.entries)
            }
        except Exception as e:
            logger.error(f"Error extracting feed info: {e}")
            return {"error": str(e)}
    
    def extract_articles(self, feed, limit: Optional[int] = None) -> List[Dict]:
        """
        Extract articles from a parsed feed.
        
        Args:
            feed: Parsed feed object from feedparser
            limit: Maximum number of articles to extract
            
        Returns:
            List of article dictionaries
        """
        articles = []
        entries = feed.entries[:limit] if limit else feed.entries
        
        for entry in entries:
            try:
                article = self._parse_entry(entry)
                articles.append(article)
            except Exception as e:
                logger.warning(f"Error parsing entry: {e}")
                continue
        
        return articles
    
    def _parse_entry(self, entry) -> Dict:
        """
        Parse a single feed entry into an article dictionary.
        
        Args:
            entry: Feed entry from feedparser
            
        Returns:
            Article dictionary
        """
        # Extract URL (try multiple possible fields)
        url = entry.get("link", "")
        
        # Extract publication date
        pub_date = None
        if hasattr(entry, "published"):
            pub_date = parse_date(entry.published)
        elif hasattr(entry, "updated"):
            pub_date = parse_date(entry.updated)
        
        # Extract content
        content = ""
        if hasattr(entry, "summary"):
            content = entry.summary
        elif hasattr(entry, "description"):
            content = entry.description
        
        # Extract author
        author = ""
        if hasattr(entry, "author"):
            author = entry.author
        elif hasattr(entry, "author_detail"):
            author = entry.author_detail.get("name", "")
        
        return {
            "title": entry.get("title", "No Title"),
            "url": url,
            "summary": content,
            "published": pub_date,
            "author": author,
            "tags": [tag.get("term", "") for tag in entry.get("tags", [])],
            "guid": entry.get("id", url)
        }
    
    def fetch_and_parse(self, feed_url: str, limit: Optional[int] = None) -> Tuple[Optional[List[Dict]], Optional[str]]:
        """
        Convenience method to fetch, parse, and extract articles in one call.
        
        Args:
            feed_url: URL of the RSS feed
            limit: Maximum number of articles to extract
            
        Returns:
            Tuple of (articles_list, error_message)
        """
        feed, error = self.fetch_feed(feed_url)
        if error:
            return None, error
        
        try:
            articles = self.extract_articles(feed, limit)
            return articles, None
        except Exception as e:
            error_msg = f"Error extracting articles: {str(e)}"
            logger.error(error_msg)
            return None, error_msg
