"""
Utility functions for the News Aggregator application
"""

import re
from datetime import datetime
from typing import Optional
import logging
import requests
import json

logger = logging.getLogger(__name__)


def validate_url(url: str) -> bool:
    """
    Validate if a string is a valid URL format.
    
    Args:
        url: URL string to validate
        
    Returns:
        True if valid URL format, False otherwise
    """
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return bool(url_pattern.match(url))


def website_to_rss(website_url: str) -> Optional[str]:
    """
    Convert a regular website URL to an RSS feed URL using rss.app.
    
    Args:
        website_url: Regular website URL (e.g., https://example.com)
        
    Returns:
        RSS feed URL if conversion successful, None otherwise
    """
    try:
        # Validate URL
        if not validate_url(website_url):
            logger.warning(f"Invalid website URL: {website_url}")
            return None
        
        # rss.app converts websites to RSS via their API
        # Send a request to get the feed
        api_url = "https://rss.app/api/feeds"
        payload = {
            "url": website_url
        }
        
        response = requests.post(api_url, json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if "feed_url" in data:
                feed_url = data["feed_url"]
                logger.info(f"Successfully converted {website_url} to RSS feed: {feed_url}")
                return feed_url
            else:
                logger.warning(f"API response missing feed_url: {data}")
                return None
        else:
            logger.warning(f"Failed to create RSS feed for {website_url}: HTTP {response.status_code}")
            return None
            
    except Exception as e:
        logger.error(f"Error converting website to RSS: {str(e)}")
        return None


def clean_text(text: str) -> str:
    """
    Clean and normalize text content.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep punctuation
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
    return text.strip()


def parse_date(date_string: Optional[str]) -> Optional[str]:
    """
    Parse and format date string to standardized format.
    
    Args:
        date_string: Date string to parse
        
    Returns:
        Formatted date string or None if parsing fails
    """
    if not date_string:
        return None
    
    try:
        # Try common date formats
        for fmt in ["%a, %d %b %Y %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"]:
            try:
                parsed = datetime.strptime(date_string, fmt)
                return parsed.strftime("%B %d, %Y at %I:%M %p")
            except ValueError:
                continue
        
        # If no format matches, return original
        logger.warning(f"Could not parse date: {date_string}")
        return date_string
    except Exception as e:
        logger.error(f"Error parsing date {date_string}: {e}")
        return None


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to maximum length with ellipsis.
    
    Args:
        text: Text to truncate
        max_length: Maximum length before truncation
        
    Returns:
        Truncated text with ellipsis if needed
    """
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(' ', 1)[0] + "..."


def count_words(text: str) -> int:
    """
    Count number of words in text.
    
    Args:
        text: Text to count words in
        
    Returns:
        Number of words
    """
    if not text:
        return 0
    return len(text.split())


def extract_domain(url: str) -> Optional[str]:
    """
    Extract domain name from URL.
    
    Args:
        url: URL to extract domain from
        
    Returns:
        Domain name or None if parsing fails
    """
    try:
        # Simple domain extraction
        pattern = r'https?://(?:www\.)?([^/]+)'
        match = re.match(pattern, url)
        return match.group(1) if match else None
    except Exception as e:
        logger.error(f"Error extracting domain from {url}: {e}")
        return None


def get_feed_entries(rss_url: str, limit: int = 5) -> Optional[list]:
    """
    Fetch the latest entries from an RSS feed using feedparser.
    
    Args:
        rss_url: URL of the RSS feed
        limit: Maximum number of entries to fetch (default: 5)
        
    Returns:
        List of dictionaries with keys: title, link, published_date
        Returns None if fetch/parse fails
    """
    import feedparser
    
    if not rss_url or not isinstance(rss_url, str):
        logger.error("RSS URL must be a non-empty string")
        return None
    
    if not validate_url(rss_url):
        logger.error(f"Invalid RSS URL format: {rss_url}")
        return None
    
    try:
        logger.info(f"Fetching RSS feed from: {rss_url}")
        
        # Parse the RSS feed
        feed = feedparser.parse(rss_url)
        
        # Check for parsing errors
        if feed.bozo:
            logger.warning(f"Feed parsing issue detected: {feed.bozo_exception}")
        
        # Check if feed has entries
        if not feed.entries:
            logger.warning(f"No entries found in feed: {rss_url}")
            return None
        
        # Extract top N entries
        entries = []
        for entry in feed.entries[:limit]:
            try:
                # Extract entry data
                title = entry.get("title", "No Title")
                link = entry.get("link", "")
                
                # Try to get published date
                published = None
                if hasattr(entry, "published"):
                    published = parse_date(entry.published)
                elif hasattr(entry, "updated"):
                    published = parse_date(entry.updated)
                
                entries.append({
                    "title": title,
                    "link": link,
                    "published_date": published
                })
            except Exception as e:
                logger.warning(f"Error extracting entry: {e}")
                continue
        
        logger.info(f"Successfully fetched {len(entries)} entries from RSS feed")
        return entries if entries else None
    
    except Exception as e:
        error_msg = f"Error fetching RSS feed from {rss_url}: {str(e)}"
        logger.error(error_msg)
        return None


def extract_article_content(url: str) -> Optional[dict]:
    """
    Extract full article content from a URL using newspaper3k + BeautifulSoup fallback.
    
    Args:
        url: URL of the article to extract
        
    Returns:
        Dictionary with keys: title, text, author, publish_date, word_count
        Returns None if extraction fails
    """
    from newspaper import Article
    from bs4 import BeautifulSoup
    
    if not url or not isinstance(url, str):
        logger.error("Article URL must be a non-empty string")
        return None
    
    if not validate_url(url):
        logger.error(f"Invalid article URL format: {url}")
        return None
    
    try:
        logger.info(f"Extracting article content from: {url}")
        
        # Try newspaper3k first
        article = Article(url, keep_article_html=False, language='en')
        article.download()
        article.parse()
        
        logger.debug(f"  - newspaper3k extracted: {len(article.text) if article.text else 0} chars")
        
        # If newspaper3k extracted very little but we have HTML, try BeautifulSoup
        if (not article.text or len(article.text.strip()) < 100) and article.html:
            logger.debug(f"  - newspaper3k extraction too small, trying BeautifulSoup...")
            soup = BeautifulSoup(article.html, 'html.parser')
            
            # Remove junk elements that aren't article content
            junk_selectors = [
                'script', 'style', 'nav', 'aside', 'footer',
                '.sidebar', '.ad', '.advertisement', '.paywall', '.subscribe',
                '.related', '.comments', '.social', '.share', '.newsletter',
                '[role="navigation"]', '[role="complementary"]',
                '.cookie', '.popup', '.modal', '.notification'
            ]
            for selector in junk_selectors:
                for element in soup.select(selector):
                    element.decompose()
            
            article_text = None
            
            # Try to find article content using common patterns
            for selector in ['main', 'article', '[role="main"]', '[role="article"]', 
                           '.article-content', '.post-content', '.entry-content', 
                           '.content', '.main-content', '.article-body', '.story-body']:
                element = soup.find(selector)
                if element:
                    article_text = element.get_text(separator='\n', strip=True)
                    if len(article_text) > 200:  # Need substantial content
                        logger.debug(f"  - Found content in {selector}")
                        break
            
            # If still not enough, try all paragraphs but filter short ones and metadata
            if not article_text or len(article_text.strip()) < 200:
                paragraphs = soup.find_all('p')
                if paragraphs:
                    # Filter out metadata/junk paragraphs using keyword patterns
                    junk_keywords = [
                        'seko', 'instagram', 'youtube', 'follow', 'subscribe', 'abonē',
                        'autortiesības', 'copyright', 'aizsargāts', 'aizliegts',
                        'likums', 'publikācijas', 'vairāk lasi', 'loading', 'advertisement',
                        'jautājumu gadījumā', 'raksti', 'konts@', '@', 'lūdzu',
                        'iegādājies abonementu', 'pieejams', 'pavelkams', 'vēlākais'
                    ]
                    
                    valid_paragraphs = []
                    for p in paragraphs:
                        text = p.get_text(strip=True).lower()
                        # Skip if too short or contains junk keywords
                        if len(text) > 40 and not any(keyword in text for keyword in junk_keywords):
                            valid_paragraphs.append(p.get_text(strip=True))
                    
                    if valid_paragraphs:
                        # Take only consecutive main paragraphs (likely article body)
                        article_text = '\n'.join(valid_paragraphs)
                        logger.debug(f"  - Filtered to {len(valid_paragraphs)}/{len(paragraphs)} valid paragraphs")
            
            if article_text and len(article_text.strip()) > 200:
                article.text = article_text
                logger.debug(f"  - BeautifulSoup extracted: {len(article.text)} chars")
        
        # Validate that content was extracted
        if not article.text or len(article.text.strip()) == 0:
            logger.warning(f"No article text extracted from: {url}")
            logger.debug(f"  - Article title: {article.title}")
            logger.debug(f"  - HTML available: {bool(article.html)}")
            return None
        
        # Extract article data
        cleaned_text = clean_text(article.text)
        
        result = {
            "title": article.title or "No Title",
            "text": cleaned_text,
            "author": ", ".join(article.authors) if article.authors else "Unknown",
            "publish_date": str(article.publish_date) if article.publish_date else None,
            "word_count": len(cleaned_text.split()),
            "raw_text": article.text,  # Include raw text for debugging
            "html_length": len(article.html) if article.html else 0  # Include HTML length
        }
        
        logger.info(f"Successfully extracted article: {result['title']} ({result['word_count']} words)")
        logger.debug(f"  Raw text length: {len(article.text)} chars, HTML length: {result['html_length']} chars")
        return result
    
    except Exception as e:
        error_msg = f"Error extracting article from {url}: {str(e)}"
        logger.error(error_msg)
        logger.debug(f"Exception type: {type(e).__name__}")
        return None
