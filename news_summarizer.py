"""
Personalized News Summarizer - Complete Application
Fetches news articles and generates AI summaries
"""

from transformers import pipeline
from newsapi import NewsApiClient
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup

# Configuration
from config import API_KEY  # Replace with your News API key

class NewsSummarizer:
    def __init__(self, api_key):
        """Initialize the news summarizer with API key and model"""
        print("Initializing News Summarizer...")
        print("Loading AI summarization model (this may take a moment)...\n")
        
        # Initialize News API client
        self.newsapi = NewsApiClient(api_key=api_key)
        
        # Load summarization model
        self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
        
        print("✓ Summarizer ready!\n")
    
    def fetch_articles(self, topic, num_articles=5):
        """Fetch news articles based on topic"""
        try:
            from_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
            
            response = self.newsapi.get_everything(
                q=topic,
                from_param=from_date,
                language='en',
                sort_by='relevancy',
                page_size=num_articles
            )
            
            if response['status'] == 'ok':
                return response['articles']
            else:
                return []
                
        except Exception as e:
            print(f"Error fetching articles: {e}")
            return []
    
    def fetch_full_article(self, url):
        """Fetch full article content from URL"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Try to find article content
            article_content = ""
            
            # Try common article tags
            article_tags = soup.find_all(['article', 'div'], class_=lambda x: x and any(
                keyword in str(x).lower() for keyword in ['article', 'content', 'story', 'post-body', 'entry-content']
            ))
            
            if article_tags:
                for tag in article_tags:
                    paragraphs = tag.find_all('p')
                    article_content = ' '.join([p.get_text().strip() for p in paragraphs])
                    if len(article_content.split()) > 100:
                        break
            
            # Fallback: get all paragraphs
            if not article_content or len(article_content.split()) < 100:
                paragraphs = soup.find_all('p')
                article_content = ' '.join([p.get_text().strip() for p in paragraphs])
            
            return article_content.strip()
            
        except Exception as e:
            print(f"   ⚠ Could not fetch full article: {str(e)[:50]}")
            return ""
    
    def clean_text(self, text):
        """Clean and prepare text for summarization"""
        import re
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?;:\-\(\)\'\"]+', ' ', text)
        
        # Remove URLs
        text = re.sub(r'http\S+|www\.\S+', '', text)
        
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def summarize_text(self, text, max_length=130, min_length=30):
        """Generate summary for given text"""
        try:
            # Clean the text
            text = self.clean_text(text)
            
            # Check if text is long enough to summarize
            word_count = len(text.split())
            if word_count < 50:
                return "Article too short to summarize effectively."
            
            # BART works best with 1024 tokens (~700-800 words)
            # Truncate if too long
            words = text.split()
            if len(words) > 700:
                text = ' '.join(words[:700])
            
            # Adjust min_length based on input length
            adjusted_min_length = min(min_length, len(words) // 3)
            adjusted_max_length = min(max_length, len(words) // 2)
            
            # Ensure min is less than max
            if adjusted_min_length >= adjusted_max_length:
                adjusted_min_length = adjusted_max_length - 10
            
            # Generate summary with error handling
            summary = self.summarizer(
                text,
                max_length=adjusted_max_length,
                min_length=max(10, adjusted_min_length),
                do_sample=False,
                truncation=True
            )
            
            return summary[0]['summary_text']
            
        except Exception as e:
            # Fallback: try with simpler parameters
            try:
                words = text.split()[:500]  # Use first 500 words only
                simple_text = ' '.join(words)
                
                summary = self.summarizer(
                    simple_text,
                    max_length=100,
                    min_length=20,
                    do_sample=False,
                    truncation=True
                )
                return summary[0]['summary_text']
            except:
                return "Could not generate summary for this article."
    
    def process_article(self, article, fetch_full=True):
        """Process a single article and return formatted result"""
        # First try content from News API
        content = article.get('content', '')
        if content:
            content = content.split('[+')[0].strip()
        
        # If not enough content, try description
        if not content or len(content.split()) < 50:
            content = article.get('description', '')
        
        # If still not enough and fetch_full is enabled, scrape the article
        if fetch_full and (not content or len(content.split()) < 50):
            print(f"   Fetching full article from web...")
            full_content = self.fetch_full_article(article.get('url', ''))
            if full_content and len(full_content.split()) > 50:
                content = full_content
        
        # Generate summary
        if content and len(content.split()) >= 50:
            print(f"   Generating AI summary...")
            summary = self.summarize_text(content)
        else:
            summary = "Could not retrieve enough content to summarize."
        
        return {
            'title': article.get('title', 'No title'),
            'source': article['source']['name'],
            'published': article.get('publishedAt', '')[:10],
            'url': article.get('url', ''),
            'summary': summary,
            'word_count': len(content.split()) if content else 0
        }
    
    def run(self, topic, num_articles=5):
        """Main function to fetch and summarize news"""
        print(f"Searching for articles about: '{topic}'")
        print("=" * 70)
        print()
        
        # Fetch articles
        articles = self.fetch_articles(topic, num_articles)
        
        if not articles:
            print("No articles found. Try a different topic or check your API key.")
            return
        
        print(f"Found {len(articles)} articles. Processing...\n")
        
        # Process each article
        for idx, article in enumerate(articles, 1):
            print(f"\n{'─' * 70}")
            print(f"📰 Article {idx} of {len(articles)}")
            print(f"{'─' * 70}")
            
            result = self.process_article(article)
            
            print(f"\n📌 Title: {result['title']}")
            print(f"📅 Published: {result['published']}")
            print(f"🏢 Source: {result['source']}")
            print(f"🔗 URL: {result['url']}")
            print(f"📊 Content: ~{result['word_count']} words")
            print(f"\n📝 AI Summary:")
            print(f"   {result['summary']}")
            
        print(f"\n{'=' * 70}")
        print(f"✓ Summarized {len(articles)} articles about '{topic}'")
        print(f"{'=' * 70}\n")


# Main execution
if __name__ == "__main__":
    print("=" * 70)
    print("       PERSONALIZED NEWS SUMMARIZER")
    print("=" * 70)
    print()
    
    # Initialize the summarizer (only once)
    summarizer = NewsSummarizer(api_key=API_KEY)
    
    # Main loop
    while True:
        # Get user input
        topic = input("Enter a topic to get news summaries (or 'exit' to quit): ").strip()
        
        # Check if user wants to exit
        if topic.lower() == 'exit':
            print("\n👋 Thank you for using the News Summarizer! Goodbye!")
            break
        
        # Handle empty input
        if not topic:
            print("⚠️  Please enter a valid topic.\n")
            continue
        
        print()
        
        # Run the summarizer
        summarizer.run(topic, num_articles=3)
        
        print()  # Add spacing before next prompt