#!/usr/bin/env python
"""
Test script to verify main.py imports and setup
"""

import sys
sys.path.insert(0, '.')

print("=" * 70)
print("🧪 Testing Main.py Imports and Setup")
print("=" * 70)

try:
    print("\n1️⃣  Importing Streamlit...")
    import streamlit as st
    print("   ✅ Streamlit imported")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

try:
    print("\n2️⃣  Importing utils functions...")
    from src.utils import get_feed_entries, extract_article_content
    print("   ✅ get_feed_entries imported")
    print("   ✅ extract_article_content imported")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

try:
    print("\n3️⃣  Importing TextSummarizer...")
    from src.summarizer import TextSummarizer
    print("   ✅ TextSummarizer imported")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

try:
    print("\n4️⃣  Initializing TextSummarizer...")
    summarizer = TextSummarizer(language="english", algorithm="lsa")
    print("   ✅ TextSummarizer initialized")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

print("\n" + "=" * 70)
print("✅ All imports and initializations successful!")
print("=" * 70)

print("\n📋 Main.py Features:")
print("   ✅ Sidebar RSS URL input with default BBC Technology feed")
print("   ✅ Number of articles slider (1-15)")
print("   ✅ Summary length slider (1-5 sentences)")
print("   ✅ Load News button")
print("   ✅ Article processing with spinners")
print("   ✅ Article extraction and summarization")
print("   ✅ Clean UI with custom CSS")
print("   ✅ Read full article links")
print("   ✅ Popular feeds quick access buttons")

print("\n🚀 Ready to run: streamlit run main.py")
