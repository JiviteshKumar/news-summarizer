# Personalized News Summarizer

An AI-powered news summarization tool that fetches articles based on user topics and generates concise summaries using a pre-trained BART model.

## Features

- 🔍 Fetch news articles from News API based on topics
- 🤖 AI-powered summarization using Hugging Face BART model
- 🌐 Web scraping for full article content
- 🔄 Continuous loop for multiple topic searches
- 📊 Word count and source information

## Technologies Used

- Python 3.8+
- Hugging Face Transformers (BART model)
- News API
- BeautifulSoup4 for web scraping
- Requests library

## Installation

1. Clone this repository:
```bash
git clone https://github.com/YOUR_USERNAME/news-summarizer.git
cd news-summarizer
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Get a free API key from [News API](https://newsapi.org/)

5. Add your API key in `news_summarizer.py` (line 11):
```python
API_KEY = 'your-api-key-here'
```

## Usage

Run the summarizer:
```bash
python news_summarizer.py
```

Enter topics to get AI-generated summaries. Type `exit` to quit.

## Example
```
Enter a topic to get news summaries (or 'exit' to quit): artificial intelligence

📰 Article 1 of 3
──────────────────────────────────────────────
📌 Title: Latest AI Breakthrough
📝 AI Summary: [Generated summary...]
```

## License

MIT License

## Author

Jivitesh Kumar