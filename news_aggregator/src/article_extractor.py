"""
Article Content Extraction Module
Handles extracting full article text using newspaper3k
"""

import logging
from typing import Optional, Dict, Tuple, List
from newspaper import Article
from src.utils import clean_text

logger = logging.getLogger(__name__)


class ArticleExtractor:
    """Extract full article content from URLs using newspaper3k"""
    
    def __init__(self, timeout: int = 15, language: str = "en"):
        """
        Initialize ArticleExtractor.
        
        Args:
            timeout: Request timeout in seconds
            language: Article language for text processing
        """
        self.timeout = timeout
        self.language = language
    
    def extract_article(self, url: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Extract full article content from a URL.
        
        Args:
            url: Article URL to extract from
            
        Returns:
            Tuple of (article_dict, error_message)
        """
        if not url:
            return None, "URL is required"
        
        try:
            logger.info(f"Extracting article from: {url}")
            
            # Create and download article
            article = Article(url, language=self.language)
            article.download()
            article.parse()
            
            # Extract content
            extracted = {
                "title": article.title or "No Title",
                "url": url,
                "content": clean_text(article.text),
                "summary": article.summary or "",
                "authors": article.authors,
                "publish_date": str(article.publish_date) if article.publish_date else None,
                "top_image": article.top_image,
                "images": article.images,
                "videos": article.movies,
                "keywords": article.keywords,
                "source": self._extract_source(url),
                "word_count": len(article.text.split()) if article.text else 0
            }
            
            logger.info(f"Successfully extracted article: {extracted['title']}")
            return extracted, None
        
        except Exception as e:
            error_msg = f"Error extracting article from {url}: {str(e)}"
            logger.error(error_msg)
            return None, error_msg
    
    def _extract_source(self, url: str) -> str:
        """
        Extract source name from URL.
        
        Args:
            url: Article URL
            
        Returns:
            Source name
        """
        try:
            # Extract domain from URL
            domain = url.replace("https://", "").replace("http://", "").split("/")[0]
            domain = domain.replace("www.", "")
            return domain
        except:
            return "Unknown"
    
    def validate_extraction(self, article_dict: Dict) -> Tuple[bool, Optional[str]]:
        """
        Validate if extracted article has sufficient content.
        
        Args:
            article_dict: Extracted article dictionary
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not article_dict.get("content"):
            return False, "No article content extracted"
        
        word_count = article_dict.get("word_count", 0)
        if word_count < 50:
            return False, f"Article too short ({word_count} words, minimum 50)"
        
        return True, None
    
    def batch_extract(self, urls: list) -> Dict[str, Tuple[Optional[Dict], Optional[str]]]:
        """
        Extract multiple articles.
        
        Args:
            urls: List of article URLs
            
        Returns:
            Dictionary mapping URL to (article_dict, error_message) tuple
        """
        results = {}
        for url in urls:
            results[url] = self.extract_article(url)
        return results
