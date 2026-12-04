
import json

with open(
    "festival_business_news.json",
    "r",
    encoding="utf-8"
) as file:
    articles = json.load(file)

print("=" * 60)
print("FESTIVAL NEWS DATA CHECK")
print("=" * 60)

print("Total records:", len(articles))

if articles:

    print("\nAvailable fields:")
    for field in articles[0].keys():
        print("-", field)

    print("\nFIRST 3 ARTICLES")

    for index, article in enumerate(articles[:3], 1):

        print("\nARTICLE:", index)
        print("State:", article.get("state"))
        print("Title:", article.get("title"))
        print("Description:", article.get("description"))
        print("Published date:", article.get("published_date"))
        print("Source:", article.get("source"))
        print("URL:", article.get("link"))

print("\nDATA CHECK COMPLETED")
