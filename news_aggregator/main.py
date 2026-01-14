"""
Personal News Aggregator & Summarizer
Main Streamlit Application
"""

import streamlit as st
import logging
from src.utils import get_feed_entries, extract_article_content, website_to_rss
from src.summarizer import TextSummarizer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize session state
if 'summarizer' not in st.session_state:
    st.session_state.summarizer = TextSummarizer(language="english", algorithm="lsa")

# Page configuration MUST come after imports, before other st calls
st.set_page_config(
    page_title="📰 News Aggregator & Summarizer",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Add custom CSS for better styling
st.markdown("""
    <style>
    .article-container {
        border-left: 4px solid #1f77b4;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        background-color: #f0f2f6;
        border-radius: 0.5rem;
    }
    .summary-text {
        color: #333;
        line-height: 1.6;
        margin: 1rem 0;
        font-size: 0.95rem;
    }
    .article-meta {
        color: #666;
        font-size: 0.9rem;
        margin-bottom: 0.5rem;
    }
    .article-title {
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    </style>
    """, unsafe_allow_html=True)

# Main header
st.title("📰 Personal News Aggregator & Summarizer")
st.markdown("Get the latest news summaries from your favorite RSS feeds!")
st.markdown("---")

# ============================================================================
# SIDEBAR - RSS Feed Configuration
# ============================================================================
with st.sidebar:
    st.header("⚙️ Feed Settings")
    st.markdown("---")
    
    # RSS Feed URL input
    default_feed = "http://feeds.bbci.co.uk/news/technology/rss.xml"
    rss_url = st.text_input(
        "📡 RSS Feed URL",
        value=st.session_state.get('rss_url_converted', default_feed),
        help="Enter the URL of your RSS feed"
    )
    
    st.markdown("---")
    st.subheader("🔗 Need an RSS Feed?")
    st.markdown("""
    Don't have an RSS feed? Use **rss.app** to create one:
    
    1. Go to https://rss.app
    2. Paste your website URL
    3. Copy the generated RSS feed URL
    4. Paste it in the RSS Feed URL field above
    """)
    
    st.markdown("---")
    
    # Number of articles to fetch
    num_articles = st.slider(
        "📊 Number of Articles",
        min_value=1,
        max_value=15,
        value=5,
        help="How many articles to fetch from the feed"
    )
    
    # Summary length
    summary_sentences = st.slider(
        "📝 Summary Length",
        min_value=1,
        max_value=5,
        value=2,
        help="Number of sentences in the summary"
    )
    
    st.markdown("---")
    
    # Load News button
    load_button = st.button("🔄 Load News", use_container_width=True, type="primary")
    
    # Info section
    st.markdown("---")
    st.write("""
    **About this app:**
    - 📥 Fetches latest articles from RSS feeds
    - 🤖 Automatically summarizes content
    - ⚡ Fast and lightweight
    - 💾 No API costs
    """)

# ============================================================================
# MAIN CONTENT - Article Display
# ============================================================================

if load_button:
    # Validate RSS URL
    if not rss_url:
        st.error("❌ Please enter a valid RSS feed URL!")
    else:
        # Fetch feed entries - keep fetching until we have enough extractable articles
        with st.spinner("📡 Fetching RSS feed..."):
            # Start by fetching a batch - multiply by 4 to account for unextractable content
            fetch_limit = num_articles * 4
            all_entries = []
            entries = get_feed_entries(rss_url, limit=fetch_limit)
            
            if entries:
                all_entries.extend(entries)
        
        if all_entries is None or len(all_entries) == 0:
            st.error("❌ Failed to fetch the RSS feed. Please check the URL and try again.")
        else:
            st.info(f"📡 Fetched {len(all_entries)} entries from feed (extracting articles)...")
            st.markdown("---")
            
            # Process and display each article
            article_count = 0
            for idx, entry in enumerate(all_entries, 1):
                # Extract article content
                with st.spinner(f"🔍 Extracting article {idx}/{len(all_entries)}..."):
                    article = extract_article_content(entry['link'])
                
                # Skip articles that couldn't be extracted (e.g., video pages)
                if article is None:
                    continue
                
                article_count += 1
                
                with st.container():
                    # Article header with title and date
                    st.markdown(f"### 📰 {article_count}. {entry['title']}")
                    
                    # Display metadata
                    if entry['published_date']:
                        st.markdown(f"<p class='article-meta'>📅 Published: {entry['published_date']}</p>", 
                                  unsafe_allow_html=True)
                    
                    # Summarize the article
                    with st.spinner(f"✨ Summarizing article {article_count}/{len(entries)}..."):
                        summary, error = st.session_state.summarizer.summarize(
                            article['text'],
                            sentences_count=summary_sentences
                        )
                    
                    if error or summary is None:
                        st.warning(f"⚠️ Could not summarize this article.")
                        with st.expander("🔍 Debug Info"):
                            st.code(f"Article Word Count: {article['word_count']}\nError: {error}")
                    else:
                        # Display summary in a nice container
                        st.markdown(f"""
                        <div class='article-container'>
                            <div class='summary-text'>
                                <strong>📋 Summary:</strong><br>
                                {summary}
                            </div>
                            <div class='article-meta'>
                                📊 Article Length: {article['word_count']} words | 
                                ✍️ Author: {article['author']}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Debug section to show cleaned text and extraction details
                        with st.expander("🔍 Debug Info - Article Extraction"):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("Cleaned Text Word Count", article['word_count'])
                                st.metric("Raw Text Length", len(article.get('raw_text', '')), "chars")
                            with col2:
                                st.metric("HTML Length", article.get('html_length', 0), "chars")
                            
                            st.subheader("Cleaned Article Text:")
                            st.text_area("Text used for summarization:", value=article['text'], height=300, disabled=True)
                            
                            st.subheader("Raw Extracted Text (before cleaning):")
                            st.text_area("Raw text from newspaper3k:", value=article.get('raw_text', ''), height=300, disabled=True)
                    
                    # Read full article button
                    col1, col2 = st.columns([3, 1])
                    with col2:
                        st.markdown(f"[🔗 Read Full Article]({entry['link']})")
                    
                    st.markdown("---")
                
                # Stop if we've reached the requested count
                if article_count >= num_articles:
                    break
            
            # Summary of displayed articles
            if article_count > 0:
                status = "✅" if article_count >= num_articles else "⚠️"
                st.success(f"{status} Successfully displayed {article_count} articles (requested: {num_articles})")
                if article_count < num_articles:
                    st.info("💡 The feed didn't have enough extractable articles. Try increasing the fetch count or using a different feed.")
            else:
                st.warning("⚠️ No articles could be extracted. Try a different feed or increase 'Number of Articles'.")
    # Default landing page
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("🚀 Getting Started")
        st.info("""
        **Welcome to your Personal News Aggregator!**
        
        1. 📡 **Configure**: Select an RSS feed URL in the sidebar
        2. 🔄 **Load**: Click "Load News" to fetch articles
        3. 📝 **Summarize**: Automatic summaries for each article
        4. 📖 **Read**: Click "Read Full Article" for the complete text
        """)
    
    with col2:
        st.header("📊 Status")
        st.write("""
        - ✅ Streamlit: Active
        - ✅ Feed Parser: Ready
        - ✅ Article Extractor: Ready
        - ✅ Summarizer: Ready
        """)
    
    # Popular feeds section
    st.markdown("---")
    st.header("📚 Popular Tech News Feeds")
    
    feeds = {
        "BBC Technology": "http://feeds.bbci.co.uk/news/technology/rss.xml",
        "TechCrunch": "http://feeds.techcrunch.com/TechCrunch/",
        "HackerNews": "https://news.ycombinator.com/rss",
    }
    
    cols = st.columns(len(feeds))
    for col, (name, url) in zip(cols, feeds.items()):
        with col:
            if st.button(f"📌 {name}", use_container_width=True):
                st.rerun()
