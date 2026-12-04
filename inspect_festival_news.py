
import json
from email.utils import parsedate_to_datetime

INPUT_FILE = "festival_business_news.json"


def format_date(date_text):
    if not date_text:
        return "Date unavailable"

    try:
        return parsedate_to_datetime(date_text).strftime(
            "%d-%b-%Y"
        )
    except Exception:
        return date_text


def main():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        articles = json.load(file)

    print("=" * 70)
    print("SANKRANTI / PONGAL NEWS - ARTICLE INSPECTION")
    print("=" * 70)

    print("Total articles:", len(articles))

    for index, article in enumerate(articles, 1):

        print("\n" + "-" * 70)
        print("ARTICLE:", index)
        print("State:", article.get("state", ""))
        print("Title:", article.get("title", ""))
        print(
            "Published date:",
            format_date(article.get("published_date", ""))
        )
        print("Source:", article.get("source", ""))
        print("Description:", article.get("description", ""))
        print("URL:", article.get("link", ""))

    print("\n" + "=" * 70)
    print("INSPECTION COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    main()
