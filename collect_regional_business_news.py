
import requests
import xml.etree.ElementTree as ET
import json
import csv
import re
import html
from datetime import datetime

# --------------------------------------------------
# REGIONAL BUSINESS NEWS RSS FEEDS
# --------------------------------------------------

FEEDS = {
    "Andhra Pradesh":
        "https://b2b.economictimes.indiatimes.com/rss/andhrapradesh",

    "Telangana":
        "https://b2b.economictimes.indiatimes.com/rss/telangana",

    "Tamil Nadu":
        "https://b2b.economictimes.indiatimes.com/rss/tamilnadu",

    "Kerala":
        "https://b2b.economictimes.indiatimes.com/rss/kerala",

    "Karnataka":
        "https://b2b.economictimes.indiatimes.com/rss/karnataka"
}

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/rss+xml, application/xml, text/xml"
}

# --------------------------------------------------
# TEXT CLEANING
# --------------------------------------------------

def clean_text(value):

    if not value:
        return ""

    value = html.unescape(value)
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value.strip()


# --------------------------------------------------
# RSS ARTICLE EXTRACTION
# --------------------------------------------------

def get_article_value(item, tag):

    element = item.find(tag)

    if element is not None:
        return clean_text(element.text)

    return ""


def extract_articles(xml_content, state):

    root = ET.fromstring(xml_content)

    # Standard RSS format
    items = root.findall(".//item")

    # Atom format fallback
    if not items:
        namespace = {
            "atom": "http://www.w3.org/2005/Atom"
        }

        items = root.findall(".//atom:entry", namespace)

        articles = []

        for item in items:

            title = item.find(
                "atom:title", namespace
            )

            summary = item.find(
                "atom:summary", namespace
            )

            if summary is None:
                summary = item.find(
                    "atom:content", namespace
                )

            link_element = item.find(
                "atom:link", namespace
            )

            published = item.find(
                "atom:published", namespace
            )

            if published is None:
                published = item.find(
                    "atom:updated", namespace
                )

            link = ""

            if link_element is not None:
                link = link_element.attrib.get("href", "")

            articles.append({
                "title": clean_text(
                    title.text if title is not None else ""
                ),
                "description": clean_text(
                    summary.text if summary is not None else ""
                ),
                "published_date": clean_text(
                    published.text if published is not None else ""
                ),
                "link": link,
                "matched_states": [state],
                "source": "Economic Times B2B",
                "feed_state": state
            })

        return articles

    articles = []

    for item in items:

        title = get_article_value(item, "title")
        description = get_article_value(item, "description")
        published_date = get_article_value(item, "pubDate")

        link = get_article_value(item, "link")

        if not link:
            link = get_article_value(item, "guid")

        if not title:
            continue

        articles.append({
            "title": title,
            "description": description,
            "published_date": published_date,
            "link": link,
            "matched_states": [state],
            "source": "Economic Times B2B",
            "feed_state": state
        })

    return articles


# --------------------------------------------------
# COLLECT NEWS
# --------------------------------------------------

all_articles = {}

print("=" * 65)
print("SOUTH INDIA REGIONAL BUSINESS NEWS COLLECTION")
print("=" * 65)

for state, feed_url in FEEDS.items():

    print("\nCollecting:", state)

    try:

        response = requests.get(
            feed_url,
            headers=HEADERS,
            timeout=30
        )

        response.raise_for_status()

        articles = extract_articles(
            response.content,
            state
        )

        print("Articles found:", len(articles))

        for article in articles:

            link = article["link"]

            # Use URL as unique article identifier.
            # If URL is unavailable, use title.
            unique_key = link if link else article["title"]

            if unique_key in all_articles:

                existing = all_articles[unique_key]

                if state not in existing["matched_states"]:
                    existing["matched_states"].append(state)

            else:
                all_articles[unique_key] = article

    except Exception as error:

        print("ERROR collecting", state, ":", str(error))


# --------------------------------------------------
# FINAL DATASET
# --------------------------------------------------

final_articles = list(all_articles.values())

print("\n" + "=" * 65)
print("COLLECTION SUMMARY")
print("=" * 65)

print("Total unique articles:", len(final_articles))

for state in FEEDS:

    count = sum(
        1 for article in final_articles
        if state in article["matched_states"]
    )

    print(state, ":", count)


# --------------------------------------------------
# SAVE JSON
# --------------------------------------------------

with open(
    "regional_business_news.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        final_articles,
        file,
        indent=4,
        ensure_ascii=False
    )


# --------------------------------------------------
# SAVE CSV
# --------------------------------------------------

csv_fields = [
    "title",
    "description",
    "published_date",
    "link",
    "matched_states",
    "source",
    "feed_state"
]

with open(
    "regional_business_news.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=csv_fields
    )

    writer.writeheader()

    for article in final_articles:

        row = article.copy()

        row["matched_states"] = ", ".join(
            row["matched_states"]
        )

        writer.writerow(row)


print("\nFiles created successfully:")
print("1. regional_business_news.json")
print("2. regional_business_news.csv")

print("\nCOLLECTION COMPLETED")
