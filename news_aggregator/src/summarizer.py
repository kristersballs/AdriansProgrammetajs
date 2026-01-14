"""
Text Summarization Module
Handles automatic summarization using sumy library
"""

import logging
from typing import Optional, Tuple, Dict
from sumy.parsers.plaintext import PlaintextParser
from sumy.utils import get_stop_words
from sumy.nlp.stemmers import Stemmer
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
from sumy.summarizers.text_rank import TextRankSummarizer
from sumy.summarizers.lex_rank import LexRankSummarizer

logger = logging.getLogger(__name__)


class TextSummarizer:
    """Summarize text content using various algorithms"""
    
    AVAILABLE_ALGORITHMS = {
        "lsa": LsaSummarizer,
        "textrank": TextRankSummarizer,
        "lexrank": LexRankSummarizer
    }
    
    def __init__(self, language: str = "english", algorithm: str = "lsa"):
        """
        Initialize TextSummarizer.
        
        Args:
            language: Language for text processing (english, czech, etc.)
            algorithm: Summarization algorithm (lsa, textrank, lexrank)
        """
        self.language = language
        self.algorithm = algorithm
        self.tokenizer = Tokenizer(language)
        self.stop_words = get_stop_words(language)
        self.stemmer = Stemmer(language)
        
        if algorithm not in self.AVAILABLE_ALGORITHMS:
            logger.warning(f"Algorithm {algorithm} not available, using lsa")
            self.algorithm = "lsa"
    
    def summarize(self, text: str, sentences_count: int = 3) -> Tuple[Optional[str], Optional[str]]:
        """
        Summarize text to specified number of sentences.
        
        Args:
            text: Text to summarize
            sentences_count: Target number of sentences in summary
            
        Returns:
            Tuple of (summary_text, error_message)
        """
        if not text or not text.strip():
            error = "Text is empty or invalid"
            logger.warning(error)
            return None, error
        
        if sentences_count < 1:
            error = "Sentences count must be at least 1"
            logger.warning(error)
            return None, error
        
        try:
            # Validate text has enough content
            word_count = len(text.split())
            if word_count < 20:
                error = f"Text too short ({word_count} words, minimum 20)"
                logger.warning(error)
                return None, error
            
            logger.info(f"Summarizing text ({word_count} words) to {sentences_count} sentences")
            
            # Parse text with tokenizer for the language
            parser = PlaintextParser.from_string(text, self.tokenizer)
            
            # Get summarizer with stemmer
            SummarizerClass = self.AVAILABLE_ALGORITHMS.get(self.algorithm, LsaSummarizer)
            summarizer = SummarizerClass(self.stemmer)
            
            # Generate summary
            summary_sentences = summarizer(parser.document, sentences_count)
            
            # Convert to string
            summary = " ".join(str(sentence) for sentence in summary_sentences)
            
            if not summary or len(summary.strip()) == 0:
                error = "Summarization returned empty result"
                logger.warning(error)
                return None, error
            
            logger.info(f"Successfully summarized using {self.algorithm} ({len(summary.split())} words)")
            return summary, None
        
        except Exception as e:
            error_msg = f"Error summarizing text: {str(e)}"
            logger.error(error_msg)
            logger.debug(f"Exception: {type(e).__name__}")
            return None, error_msg
    
    def validate_text(self, text: str, min_words: int = 50) -> Tuple[bool, Optional[str]]:
        """
        Validate if text is suitable for summarization.
        
        Args:
            text: Text to validate
            min_words: Minimum word count required
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not text or not text.strip():
            return False, "Text is empty"
        
        word_count = len(text.split())
        if word_count < min_words:
            return False, f"Text too short ({word_count} words, minimum {min_words})"
        
        return True, None
    
    def summarize_with_ratio(self, text: str, ratio: float = 0.3) -> Tuple[Optional[str], Optional[str]]:
        """
        Summarize text to a ratio of original length.
        
        Args:
            text: Text to summarize
            ratio: Summary ratio (0.0 to 1.0)
            
        Returns:
            Tuple of (summary_text, error_message)
        """
        if not 0 < ratio <= 1:
            return None, "Ratio must be between 0 and 1"
        
        # Calculate sentences to keep
        sentence_count = len(text.split('.'))
        target_sentences = max(1, int(sentence_count * ratio))
        
        return self.summarize(text, target_sentences)
    
    def batch_summarize(self, texts: list, sentences_count: int = 3) -> Dict[int, Tuple[Optional[str], Optional[str]]]:
        """
        Summarize multiple texts.
        
        Args:
            texts: List of texts to summarize
            sentences_count: Target number of sentences per summary
            
        Returns:
            Dictionary mapping index to (summary_text, error_message) tuple
        """
        results = {}
        for idx, text in enumerate(texts):
            results[idx] = self.summarize(text, sentences_count)
        return results
    
    def change_algorithm(self, algorithm: str) -> Tuple[bool, Optional[str]]:
        """
        Change the summarization algorithm.
        
        Args:
            algorithm: New algorithm (lsa, textrank, lexrank)
            
        Returns:
            Tuple of (success, error_message)
        """
        if algorithm not in self.AVAILABLE_ALGORITHMS:
            return False, f"Algorithm must be one of {list(self.AVAILABLE_ALGORITHMS.keys())}"
        
        self.algorithm = algorithm
        logger.info(f"Changed summarization algorithm to {algorithm}")
        return True, None
