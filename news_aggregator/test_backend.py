#!/usr/bin/env python
"""
Test script for backend functions
"""

from src.utils import get_feed_entries, extract_article_content

print("=" * 60)
print("🧪 Testing Backend Functions")
print("=" * 60)

# Test 1: Import verification
print("\n✅ Test 1: Function Imports")
print(f"  - get_feed_entries: {get_feed_entries.__name__}")
print(f"  - extract_article_content: {extract_article_content.__name__}")

# Test 2: Test get_feed_entries with a real RSS feed
print("\n📡 Test 2: Fetching RSS Feed Entries")
rss_url = "https://feeds.techcrunch.com/TechCrunch/"
print(f"  Testing with: {rss_url}")
entries = get_feed_entries(rss_url, limit=3)

if entries:
    print(f"  ✅ Successfully fetched {len(entries)} entries:")
    for i, entry in enumerate(entries, 1):
        print(f"\n  Entry {i}:")
        print(f"    - Title: {entry['title'][:60]}...")
        print(f"    - Link: {entry['link']}")
        print(f"    - Published: {entry['published_date']}")
else:
    print("  ❌ Failed to fetch entries")

# Test 3: Test with invalid URL
print("\n🔍 Test 3: Error Handling - Invalid URL")
result = get_feed_entries("not-a-valid-url")
print(f"  Invalid URL handling: {'✅ Passed' if result is None else '❌ Failed'}")

# Test 4: Test extract_article_content with a real article
print("\n📰 Test 4: Extracting Article Content")
if entries:
    article_url = entries[0]['link']
    print(f"  Testing with: {article_url}")
    article = extract_article_content(article_url)
    
    if article:
        print(f"  ✅ Successfully extracted article:")
        print(f"    - Title: {article['title'][:60]}...")
        print(f"    - Author: {article['author']}")
        print(f"    - Word Count: {article['word_count']}")
        print(f"    - Publish Date: {article['publish_date']}")
        print(f"    - Text Preview: {article['text'][:100]}...")
    else:
        print("  ❌ Failed to extract article")

# Test 5: Test with invalid article URL
print("\n🔍 Test 5: Error Handling - Invalid Article URL")
result = extract_article_content("not-a-valid-url")
print(f"  Invalid URL handling: {'✅ Passed' if result is None else '❌ Failed'}")

print("\n" + "=" * 60)
print("✅ All Tests Completed!")
print("=" * 60)
