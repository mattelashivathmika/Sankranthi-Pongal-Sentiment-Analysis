
import requests
import xml.etree.ElementTree as ET
import json
import csv
import time
from urllib.parse import quote_plus
from email.utils import parsedate_to_datetime

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

BASE_URL = "https://news.google.com/rss/search?q="

# Search terms for each state.
STATE_QUERIES = {
    "Andhra Pradesh": [
        '"Sankranti" "Andhra Pradesh" (business OR retail OR tourism OR agriculture)',
        '"Sankranthi" Andhra Pradesh (markets OR travel OR shopping)',
    ],
    "Telangana": [
        '"Sankranti" Telangana (business OR retail OR tourism OR agriculture)',
        '"Sankranthi" Hyderabad (markets OR travel OR shopping)',
    ],
    "Tamil Nadu": [
        '"Pongal" "Tamil Nadu" (business OR retail OR tourism OR agriculture)',
        '"Pongal festival" Tamil Nadu (markets OR travel OR shopping)',
    ],
    "Kerala": [
        '"Makar Sankranti" Kerala (business OR tourism OR retail)',
        '"harvest festival" Kerala (business OR agriculture OR tourism)',
    ],
    "Karnataka": [
        '"Sankranti" Karnataka (business OR retail OR tourism OR agriculture)',
        '"Makar Sankranti" Karnataka (markets OR travel OR shopping)',
    ],
}


def clean_text(value):
    if not value:
        return ""

    return " ".join(value.split())


def collect_feed(state, query):

    # Restrict the search to recent pre-festival news.
    date_filter = " after:2026-10-31 before:2026-12-05"

    full_query = query + date_filter

    url = (
        BASE_URL
        + quote_plus(full_query)
        + "&hl=en-IN&gl=IN&ceid=IN:en"
    )

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=25
        )

        response.raise_for_status()

        root = ET.fromstring(response.content)

        records = []

        for item in root.findall(".//item"):

            title = clean_text(
                item.findtext("title", "")
            )

            link = clean_text(
                item.findtext("link", "")
            )

            description = clean_text(
                item.findtext("description", "")
            )

            published_date = clean_text(
                item.findtext("pubDate", "")
            )

            source_element = item.find("source")

            source = ""

            if source_element is not None:
                source = clean_text(source_element.text or "")

            records.append({
                "state": state,
                "search_query": query,
                "title": title,
                "description": description,
                "published_date": published_date,
                "source": source,
                "link": link,
            })

        print(
            state,
            "|",
            "Articles:",
            len(records),
            "|",
            "Status:",
            response.status_code
        )

        return records

    except Exception as error:

        print(
            "ERROR:",
            state,
            "|",
            str(error)
        )

        return []


def main():

    print("=" * 65)
    print("SANKRANTI / PONGAL FESTIVAL BUSINESS NEWS COLLECTION")
    print("=" * 65)

    all_articles = []
    seen_links = set()

    for state, queries in STATE_QUERIES.items():

        for query in queries:

            print("\nSearching:", state)
            records = collect_feed(state, query)

            for article in records:

                link = article["link"]

                if link and link not in seen_links:
                    seen_links.add(link)
                    all_articles.append(article)

            # Avoid sending requests too quickly.
            time.sleep(1)

    # Save JSON.
    with open(
        "festival_business_news.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_articles,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Save CSV.
    fieldnames = [
        "state",
        "search_query",
        "title",
        "description",
        "published_date",
        "source",
        "link",
    ]

    with open(
        "festival_business_news.csv",
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(all_articles)

    # Summary.
    print("\n" + "=" * 65)
    print("COLLECTION SUMMARY")
    print("=" * 65)

    print("Total unique articles:", len(all_articles))

    print("\nSTATE-WISE ARTICLE COUNTS:")

    for state in STATE_QUERIES:

        count = sum(
            1 for article in all_articles
            if article["state"] == state
        )

        print(state, ":", count)

    print("\nSaved files:")
    print("festival_business_news.json")
    print("festival_business_news.csv")

    print("\nCOLLECTION COMPLETED")


if __name__ == "__main__":
    main()
