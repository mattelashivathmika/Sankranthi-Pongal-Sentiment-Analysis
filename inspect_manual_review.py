
import json

FILE = "articles_needing_manual_review.json"

with open(FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)

print("=" * 75)
print("ARTICLES NEEDING MANUAL REVIEW")
print("=" * 75)

print("Total articles:", len(articles))

for i, article in enumerate(articles, start=1):

    print("\n" + "-" * 75)
    print("ARTICLE:", i)

    print("Title:", article.get("title", ""))
    print("Description:", article.get("description", ""))
    print("Original states:", article.get("original_matched_states", []))
    print("Detected states:", article.get("validated_states", []))
    print("Evidence:", article.get("state_evidence", {}))
    print("Status:", article.get("validation_status", ""))
    print("URL:", article.get("url", ""))

print("\n" + "=" * 75)
print("MANUAL REVIEW INSPECTION COMPLETED")
print("=" * 75)
