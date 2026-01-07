"""
Test script to verify the summarization model works
"""

from transformers import pipeline

print("Loading summarization model...")
print("This may take a minute on first run as it downloads the model...\n")

# Load the summarization pipeline with BART model
# BART is great for summarization tasks
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

print("✓ Model loaded successfully!\n")

# Test article
test_article = """
Artificial intelligence continues to transform industries worldwide. 
Companies are increasingly adopting AI technologies to improve efficiency 
and customer experience. Machine learning algorithms are being used in 
healthcare to predict diseases, in finance to detect fraud, and in 
retail to personalize shopping experiences. Experts predict that AI 
will create millions of new jobs while also requiring workers to 
develop new skills. The technology is advancing rapidly, with 
breakthroughs in natural language processing and computer vision 
leading the way. However, concerns about privacy, bias, and job 
displacement remain important topics of discussion.
"""

print("Testing with sample article:")
print("-" * 50)
print(test_article.strip())
print("-" * 50)

# Generate summary
print("\nGenerating summary...\n")
summary = summarizer(test_article, max_length=60, min_length=25, do_sample=False)

print("Summary:")
print("-" * 50)
print(summary[0]['summary_text'])
print("-" * 50)

print("\n✓ Summarization is working! Ready for next step.")