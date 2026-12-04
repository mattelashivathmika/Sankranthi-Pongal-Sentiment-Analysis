
import json

# Load regional candidate articles

with open(
    "business_news_state_candidates.json",
    "r",
    encoding="utf-8"
) as file:

    articles = json.load(file)


print("=" * 60)
print("SOUTH INDIA BUSINESS NEWS - ARTICLE INSPECTION")
print("=" * 60)

print("Total candidate articles:", len(articles))


for index, article in enumerate(articles, start=1):

    print("\n" + "-" * 60)

    print("ARTICLE:", index)

    print("Category:", article.get("category"))

    print("Matched States:", article.get("matched_states"))

    print("Title:", article.get("title"))

    print("Published Date:", article.get("published_date"))

    print("Description:", article.get("description"))

    print("Source:", article.get("source"))

    print("Original URL:", article.get("link"))


print("\nINSPECTION COMPLETED")
