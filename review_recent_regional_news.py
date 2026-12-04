
import json

with open(
    "recent_business_news.json",
    "r",
    encoding="utf-8"
) as file:
    articles = json.load(file)

regional_articles = [
    article for article in articles
    if article.get("matched_states")
]

print("=" * 65)
print("RECENT SOUTH INDIA REGIONAL BUSINESS NEWS")
print("=" * 65)

print("Regional articles found:", len(regional_articles))

for index, article in enumerate(regional_articles, 1):

    print("\n" + "-" * 65)
    print("ARTICLE:", index)
    print("Title:", article.get("title"))
    print("Date:", article.get("published_date"))
    print("States:", article.get("matched_states"))
    print("Description:", article.get("description"))
    print("Source:", article.get("source"))
    print("URL:", article.get("link"))

print("\nREVIEW COMPLETED")
