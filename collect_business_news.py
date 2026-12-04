
import requests
import xml.etree.ElementTree as ET
import json
import csv
import re
import html
from datetime import datetime

# ==========================================
# 1. RSS FEEDS
# ==========================================

FEEDS = {
    "Retail": "https://retail.economictimes.indiatimes.com/rss/topstories",
    "Travel": "https://travel.economictimes.indiatimes.com/rss/recentstories",
    "Hospitality": "https://hospitality.economictimes.indiatimes.com/rss/lateststories"
}

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/rss+xml, application/xml, text/xml"
}


# ==========================================
# 2. SOUTH INDIAN STATE KEYWORDS
# ==========================================

STATE_KEYWORDS = {
    "Andhra Pradesh": [
        "andhra pradesh", "vijayawada", "visakhapatnam",
        "vizag", "guntur", "tirupati", "kakinada",
        "rajahmundry", "eluru", "bhimavaram"
    ],

    "Telangana": [
        "telangana", "telengana", "hyderabad",
        "warangal", "karimnagar", "nizamabad",
        "khammam", "nalgonda", "mahabubnagar"
    ],

    "Tamil Nadu": [
        "tamil nadu", "chennai", "coimbatore",
        "madurai", "salem", "tiruchirappalli",
        "tirunelveli", "erode", "thanjavur"
    ],

    "Kerala": [
        "kerala", "keralam", "kochi", "cochin",
        "thiruvananthapuram", "trivandrum",
        "kozhikode", "calicut", "thrissur",
        "palakkad", "wayanad"
    ],

    "Karnataka": [
        "karnataka", "bengaluru", "bangalore",
        "mysuru", "mysore", "mangaluru",
        "mangalore", "hubballi", "dharwad",
        "belagavi", "davangere", "kalaburagi"
    ]
}


# ==========================================
# 3. CLEAN TEXT
# ==========================================

def clean_text(text):

    if not text:
        return ""

    text = html.unescape(text)

    text = re.sub(
        r"<[^>]+>",
        " ",
        text
    )

    return re.sub(r"\s+", " ", text).strip()


# ==========================================
# 4. FETCH AND PARSE ONE FEED
# ==========================================

def collect_feed(category, url):

    print("\nCollecting:", category)

    articles = []

    try:

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=30
        )

        response.raise_for_status()

        root = ET.fromstring(response.content)

        for item in root.iter():

            tag = item.tag.split("}")[-1].lower()

            if tag not in ("item", "entry"):
                continue

            article = {
                "category": category,
                "source": "Economic Times B2B"
            }

            for child in item:

                field = child.tag.split("}")[-1].lower()

                if field == "link":

                    article["link"] = (
                        child.attrib.get("href")
                        or child.text
                        or ""
                    ).strip()

                elif field in (
                    "title",
                    "description",
                    "summary",
                    "pubdate",
                    "published",
                    "updated"
                ):

                    article[field] = clean_text(
                        "".join(child.itertext())
                    )

            article["title"] = article.get("title", "")
            article["description"] = (
                article.get("description")
                or article.get("summary", "")
            )

            article["published_date"] = (
                article.get("pubdate")
                or article.get("published")
                or article.get("updated", "")
            )

            if article["title"] and article.get("link"):
                articles.append(article)

        print("Articles collected:", len(articles))

    except requests.exceptions.RequestException as error:

        print("Connection error:", error)

    except ET.ParseError as error:

        print("XML parsing error:", error)

    return articles


# ==========================================
# 5. IDENTIFY STATE-RELATED ARTICLES
# ==========================================

def identify_states(articles):

    regional_articles = []

    for article in articles:

        text = (
            article["title"] + " " +
            article["description"]
        ).lower()

        matched_states = []

        for state, keywords in STATE_KEYWORDS.items():

            if any(keyword in text for keyword in keywords):
                matched_states.append(state)

        article["matched_states"] = matched_states

        if matched_states:
            regional_articles.append(article)

    return regional_articles


# ==========================================
# 6. SAVE JSON FILE
# ==========================================

def save_json(filename, data):

    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Saved:", filename)


# ==========================================
# 7. SAVE CSV FILE
# ==========================================

def save_csv(filename, data):

    if not data:
        print("No records available for:", filename)
        return

    fields = [
        "category",
        "source",
        "title",
        "description",
        "published_date",
        "link",
        "matched_states"
    ]

    with open(
        filename,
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

        for article in data:

            row = article.copy()

            row["matched_states"] = ", ".join(
                row.get("matched_states", [])
            )

            writer.writerow(row)

    print("Saved:", filename)


# ==========================================
# 8. MAIN PROGRAM
# ==========================================

def main():

    print("=" * 55)
    print("SOUTH INDIA BUSINESS NEWS COLLECTION")
    print("=" * 55)

    all_articles = []

    for category, url in FEEDS.items():

        articles = collect_feed(category, url)

        all_articles.extend(articles)

    # Remove duplicate article URLs
    unique_articles = {}

    for article in all_articles:

        unique_articles[article["link"]] = article

    all_articles = list(unique_articles.values())

    # Find articles mentioning South Indian regions
    regional_articles = identify_states(all_articles)

    print("\n========== FINAL SUMMARY ==========")

    print("Total unique articles:", len(all_articles))
    print("South Indian regional matches:", len(regional_articles))

    print("\nCATEGORY-WISE COUNT:")

    for category in FEEDS:

        count = sum(
            1 for article in all_articles
            if article["category"] == category
        )

        print(category, ":", count)

    print("\nSTATE-WISE MATCH COUNT:")

    for state in STATE_KEYWORDS:

        count = sum(
            1 for article in regional_articles
            if state in article["matched_states"]
        )

        print(state, ":", count)

    # Save collected data
    save_json("business_news_raw.json", all_articles)

    save_json(
        "business_news_state_candidates.json",
        regional_articles
    )

    save_csv("business_news_raw.csv", all_articles)

    save_csv(
        "business_news_state_candidates.csv",
        regional_articles
    )

    print("\n========== PROCESS COMPLETED ==========")


if __name__ == "__main__":
    main()
