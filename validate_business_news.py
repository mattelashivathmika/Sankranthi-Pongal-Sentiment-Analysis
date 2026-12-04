
import json
import csv
from datetime import datetime
from email.utils import parsedate_to_datetime

FILES = [
    "business_news_raw.json",
    "regional_business_news.json"
]

START_DATE = datetime(2026, 11, 1)
END_DATE = datetime(2026, 12, 4, 23, 59, 59)

all_articles = {}
older_articles = []
undated_articles = []

for filename in FILES:

    print("Reading:", filename)

    with open(filename, "r", encoding="utf-8") as file:
        articles = json.load(file)

    for article in articles:

        link = article.get("link", "").strip()
        title = article.get("title", "").strip()

        unique_key = link if link else title.lower()

        if not unique_key:
            continue

        if unique_key in all_articles:
            existing = all_articles[unique_key]

            states = set(existing.get("matched_states", []))
            states.update(article.get("matched_states", []))

            existing["matched_states"] = sorted(states)

        else:
            all_articles[unique_key] = article.copy()


recent_articles = []

for article in all_articles.values():

    published = article.get("published_date", "")

    try:
        article_date = parsedate_to_datetime(published)

        if article_date.tzinfo is not None:
            article_date = article_date.replace(tzinfo=None)

        if START_DATE <= article_date <= END_DATE:
            recent_articles.append(article)

        else:
            older_articles.append(article)

    except Exception:
        undated_articles.append(article)


def save_json(filename, data):

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


save_json("recent_business_news.json", recent_articles)
save_json("older_business_news.json", older_articles)
save_json("undated_business_news.json", undated_articles)


# Save recent articles as CSV
fields = [
    "title",
    "description",
    "published_date",
    "link",
    "matched_states",
    "source",
    "feed_state"
]

with open(
    "recent_business_news.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fields,
        extrasaction="ignore"
    )

    writer.writeheader()

    for article in recent_articles:

        row = article.copy()

        states = row.get("matched_states", [])

        if isinstance(states, list):
            row["matched_states"] = ", ".join(states)

        writer.writerow(row)


print("\n" + "=" * 60)
print("BUSINESS NEWS DATE VALIDATION")
print("=" * 60)

print("Total unique articles:", len(all_articles))
print("Recent articles:", len(recent_articles))
print("Older articles:", len(older_articles))
print("Undated articles:", len(undated_articles))

print("\nRECENT ARTICLE DETAILS")

for index, article in enumerate(recent_articles, 1):

    print("\n", index)
    print("Title:", article.get("title"))
    print("Date:", article.get("published_date"))
    print("States:", article.get("matched_states", []))
    print("URL:", article.get("link"))

print("\nFiles created:")
print("1. recent_business_news.json")
print("2. recent_business_news.csv")
print("3. older_business_news.json")
print("4. undated_business_news.json")

print("\nVALIDATION COMPLETED")
