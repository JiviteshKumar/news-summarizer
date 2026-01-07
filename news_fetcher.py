"""
News API integration - Fetch articles based on user topics
"""

from newsapi import NewsApiClient
from datetime import datetime, timedelta

# Initialize News API client
# Replace 'YOUR_API_KEY_HERE' with your actual API key
API_KEY = ' 07d54d1b2ed04f0699a9d2b61b13c336'
newsapi = NewsApiClient(api_key=API_KEY)

def fetch_news(topic, num_articles=5):
    """
    Fetch news articles based on a topic
    
    Args:
        topic: Search topic/keyword
        num_articles: Number of articles to fetch
    
    Returns:
        List of article dictionaries
    """
    try:
        # Get articles from the past 7 days
        from_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        # Fetch articles
        response = newsapi.get_everything(
            q=topic,
            from_param=from_date,
            language='en',
            sort_by='relevancy',
            page_size=num_articles
        )
        
        if response['status'] == 'ok':
            articles = response['articles']
            print(f"✓ Found {len(articles)} articles about '{topic}'\n")
            return articles
        else:
            print("Error fetching news")
            return []
            
    except Exception as e:
        print(f"Error: {e}")
        return []

def display_article(article, index):
    """Display article information in a readable format"""
    print(f"\n{'='*60}")
    print(f"Article {index + 1}")
    print(f"{'='*60}")
    print(f"Title: {article['title']}")
    print(f"Source: {article['source']['name']}")
    print(f"Published: {article['publishedAt'][:10]}")
    print(f"URL: {article['url']}")
    print(f"\nDescription:")
    print(article['description'] if article['description'] else "No description available")
    print(f"\nContent Preview:")
    content = article['content'] if article['content'] else article['description']
    if content:
        # Clean up content (News API often adds [+chars] at the end)
        content = content.split('[+')[0].strip()
        print(content[:500] + "..." if len(content) > 500 else content)
    else:
        print("No content available")

# Test the news fetcher
if __name__ == "__main__":
    print("Testing News API Integration\n")
    
    # Test topic
    test_topic = "climate change"
    
    print(f"Fetching articles about: {test_topic}\n")
    articles = fetch_news(test_topic, num_articles=3)
    
    if articles:
        for idx, article in enumerate(articles):
            display_article(article, idx)
        
        print(f"\n{'='*60}")
        print("✓ News API is working! Ready to combine with summarizer.")
        print(f"{'='*60}")
    else:
        print("\n⚠ No articles found. Check your API key and internet connection.")