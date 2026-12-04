
import json
from collections import Counter

FILE = "festival_sentiment_results.json"

with open(FILE, "r", encoding="utf-8") as file:
    results = json.load(file)

print("=" * 65)
print("GEMINI ERROR INSPECTION")
print("=" * 65)

print("Total records:", len(results))

errors = Counter()

for article in results:

    if article.get("analysis_status") == "Failed":

        error = article.get("reason", "Unknown error")
        errors[error] += 1

print("\nERROR SUMMARY:")

for error, count in errors.items():

    print("\nOccurrences:", count)
    print("Error:", error)

print("\nFIRST FAILED ARTICLE:")

for article in results:

    if article.get("analysis_status") == "Failed":

        print("Title:", article.get("title"))
        print("Reason:", article.get("reason"))
        break

print("\nERROR INSPECTION COMPLETED")
