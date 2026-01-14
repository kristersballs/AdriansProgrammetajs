# 📰 Personal News Aggregator & Summarizer

A Python application that fetches RSS feeds, extracts full article content, and automatically summarizes them using local NLP models.

## Features

✨ **Core Features**
- 📥 Fetch articles from multiple RSS feeds
- 📝 Extract full article text using newspaper3k
- 🤖 Automatic text summarization using sumy
- 🎨 Clean web interface with Streamlit
- ⚡ Local processing (no API costs)

📊 **Planned Features**
- Feed management (add, remove, edit feeds)
- Article caching and history
- Search and filtering capabilities
- User preferences and settings
- Export to PDF/Email

## Tech Stack

| Component | Library | Version |
|-----------|---------|---------|
| **UI** | Streamlit | 1.28.1 |
| **RSS Parsing** | feedparser | 6.0.10 |
| **Article Extraction** | newspaper3k | 0.9.8 |
| **Summarization** | sumy | 0.12.0 |
| **NLP** | NLTK | 3.8.1 |
| **HTML Parsing** | Beautiful Soup | 4.12.2 |
| **XML Parsing** | lxml | 4.9.3 |

## Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. **Clone or navigate to the project directory**
   ```bash
   cd news_aggregator
   ```

2. **Create a virtual environment** (optional but recommended)
   ```bash
   # On Windows
   python -m venv venv
   venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download NLTK data** (required for sumy summarization)
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger')"
   ```

## Usage

### Run the Streamlit App

```bash
streamlit run main.py
```

The app will open in your default browser at `http://localhost:8501`

### Project Structure

```
news_aggregator/
├── main.py                    # Main Streamlit application
├── requirements.txt           # Python dependencies
├── config/
│   └── settings.py           # Configuration and constants
├── src/
│   ├── feed_parser.py        # RSS feed fetching and parsing
│   ├── article_extractor.py  # Article content extraction
│   ├── summarizer.py         # Text summarization
│   └── utils.py              # Utility functions
└── data/
    └── feeds.json            # Saved RSS feeds
```

## Module Documentation

### `feed_parser.py`
Handles RSS feed fetching and parsing using feedparser.
- `FeedParser.fetch_feed()` - Fetch and parse RSS feed
- `FeedParser.extract_articles()` - Extract articles from feed
- `FeedParser.fetch_and_parse()` - Convenience method for complete workflow

### `article_extractor.py`
Extracts full article text from URLs using newspaper3k.
- `ArticleExtractor.extract_article()` - Extract single article
- `ArticleExtractor.batch_extract()` - Extract multiple articles
- `ArticleExtractor.validate_extraction()` - Validate extracted content

### `summarizer.py`
Generates text summaries using sumy library.
- `TextSummarizer.summarize()` - Summarize text
- `TextSummarizer.summarize_with_ratio()` - Summarize by ratio
- `TextSummarizer.batch_summarize()` - Summarize multiple texts
- Algorithms: LSA, TextRank, LexRank

### `utils.py`
Helper functions for validation and text processing.
- `validate_url()` - Validate URL format
- `clean_text()` - Clean and normalize text
- `parse_date()` - Parse date strings
- `count_words()` - Count words in text

## Quick Example

```python
from src.feed_parser import FeedParser
from src.article_extractor import ArticleExtractor
from src.summarizer import TextSummarizer

# Initialize components
parser = FeedParser()
extractor = ArticleExtractor()
summarizer = TextSummarizer()

# Fetch articles from RSS feed
articles, error = parser.fetch_and_parse(
    "http://feeds.techcrunch.com/TechCrunch/",
    limit=5
)

# Extract and summarize first article
for article in articles[:1]:
    extracted, error = extractor.extract_article(article["url"])
    if extracted:
        summary, error = summarizer.summarize(extracted["content"], sentences_count=3)
        print(f"Title: {extracted['title']}")
        print(f"Summary: {summary}")
```

## Configuration

Edit `config/settings.py` to customize:
- Default RSS feeds
- Summarization algorithm (LSA, TextRank, LexRank)
- Summary length (number of sentences)
- Request timeouts
- Caching settings

## Troubleshooting

### Issue: NLTK data not found
**Solution:**
```bash
python -m nltk.downloader punkt averaged_perceptron_tagger
```

### Issue: Newspaper3k extraction fails
- Ensure the URL is valid and accessible
- Some articles may block automated extraction
- Check network connectivity

### Issue: Streamlit not starting
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Try clearing Streamlit cache: `streamlit cache clear`

## Performance Tips

- **Caching**: Enable caching in settings to avoid re-fetching articles
- **Batch Processing**: Use batch methods for multiple articles
- **Algorithm Selection**: LSA is fastest, TextRank is more accurate
- **Summary Length**: Shorter summaries (1-2 sentences) process faster

## Future Enhancements

- [ ] Database integration for article storage
- [ ] Advanced filtering and search
- [ ] Multiple language support
- [ ] Machine learning for topic classification
- [ ] API integration for external summarization
- [ ] Article recommendations
- [ ] Mobile app
- [ ] Email digest feature

## Contributing

Contributions welcome! Areas for improvement:
- Additional summarization algorithms
- Better error handling
- Performance optimization
- Test coverage
- UI/UX improvements

## License

This project is open source and available for personal use.

## Support

For issues or questions, please check the troubleshooting section or review the module documentation.

---

**Version:** 0.1.0  
**Last Updated:** January 2026  
**Author:** Your Name
