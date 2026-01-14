# Personal News Aggregator & Summarizer - Project Structure

## Directory Layout
```
news_aggregator/
├── main.py                          # Entry point - Streamlit app
├── requirements.txt                 # Python dependencies
├── PROJECT_STRUCTURE.md             # This file
├── config/
│   └── settings.py                  # App configuration & constants
├── src/
│   ├── __init__.py
│   ├── feed_parser.py               # RSS feed parsing logic
│   ├── article_extractor.py         # Article content extraction using newspaper3k
│   ├── summarizer.py                # Text summarization logic using sumy
│   └── utils.py                     # Helper functions (date formatting, etc.)
├── data/
│   └── feeds.json                   # Saved RSS feeds (user preferences)
└── tests/
    ├── __init__.py
    ├── test_feed_parser.py          # Tests for feed parsing
    ├── test_article_extractor.py    # Tests for article extraction
    └── test_summarizer.py           # Tests for summarization
```

## File Descriptions

### Core Files
- **main.py**: Main Streamlit application entry point. Handles UI, user interactions, and orchestrates the workflow.
- **requirements.txt**: All Python package dependencies with pinned versions.
- **PROJECT_STRUCTURE.md**: Documentation of the project structure and file purposes.

### Config Module (`config/`)
- **settings.py**: 
  - App configuration (title, description)
  - Constants (feed list, summarization settings)
  - Logging configuration
  - API timeouts and cache settings

### Source Module (`src/`)
- **feed_parser.py**:
  - Fetch and parse RSS feeds using feedparser
  - Validate feed URLs
  - Extract feed metadata (title, description)
  - Handle errors gracefully

- **article_extractor.py**:
  - Use newspaper3k to extract full article text
  - Clean and validate extracted content
  - Handle extraction failures
  - Cache articles if needed

- **summarizer.py**:
  - Summarize extracted text using sumy
  - Support multiple summarization algorithms (LSA, LexRank, etc.)
  - Handle edge cases (very short texts, non-English content)
  - Return concise summaries with configurable length

- **utils.py**:
  - Date parsing and formatting utilities
  - Text cleaning functions
  - URL validation helpers
  - Generic helper functions

### Data Module (`data/`)
- **feeds.json**: Store user's saved RSS feed URLs in JSON format
  ```json
  {
    "feeds": [
      {"name": "TechCrunch", "url": "http://feeds.techcrunch.com/TechCrunch/"},
      {"name": "BBC News", "url": "http://feeds.bbc.co.uk/news/rss.xml"}
    ]
  }
  ```

### Tests Module (`tests/`)
- Unit tests for each module to ensure reliability

## Workflow
1. User inputs RSS feed URL via Streamlit UI
2. `feed_parser.py` fetches and parses the RSS feed
3. For each article, `article_extractor.py` retrieves the full text
4. `summarizer.py` generates a concise summary
5. Results displayed in Streamlit UI with filtering/sorting options
