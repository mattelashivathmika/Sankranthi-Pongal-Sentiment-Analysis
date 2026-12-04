
import json
from collections import Counter

FILE = "festival_sentiment_results.json"

with open(FILE, "r", encoding="utf-8") as file:
    results = json.load(file)

print("=" * 70)
print("SENTIMENT QUALITY INSPECTION")
print("=" * 70)

# Inspect failed articles
failed = [
    item for item in results
    if item.get("analysis_status") == "Failed"
]

print("\nFAILED ARTICLES:", len(failed))

for index, article in enumerate(failed, start=1):
    print("\n", index, article.get("title"))
    print("Error:", article.get("reason_for_failure"))

# Inspect invalid sentiment categories
valid_sentiments = {
    "Positive",
    "Negative",
    "Neutral",
    "Mixed",
    "Insufficient Evidence"
}

successful = [
    item for item in results
    if item.get("analysis_status") == "Success"
]

print("\nINVALID PUBLIC SENTIMENT VALUES:")

for article in successful:
    value = article.get("public_sentiment")

    if value not in valid_sentiments:
        print("\nTitle:", article.get("title"))
        print("Invalid value:", value)
        print("Reason:", article.get("reason"))

print("\n" + "=" * 70)
print("INSPECTION COMPLETED")
print("=" * 70)
