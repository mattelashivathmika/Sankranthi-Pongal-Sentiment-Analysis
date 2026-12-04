
import json
import re
from collections import Counter

INPUT_FILE = "festival_business_news.json"

CATEGORIES = {
    "Agriculture": [
        "farmer", "harvest", "crop", "paddy", "rice",
        "sugarcane", "agriculture", "mandi", "procurement"
    ],
    "Retail and Shopping": [
        "shopping", "retail", "sales", "market",
        "consumer", "discount", "purchase", "textile"
    ],
    "Food and Hospitality": [
        "food", "restaurant", "hotel", "sweet",
        "catering", "hospitality", "food business"
    ],
    "Travel and Tourism": [
        "travel", "tourism", "hotel booking", "tourist",
        "flight", "train", "bus", "destination"
    ],
    "Festival Business": [
        "sankranti", "sankranthi", "pongal",
        "festival", "kite", "sugarcane", "celebration"
    ],
}

SENTIMENT_KEYWORDS = {
    "Positive": [
        "growth", "increase", "profit", "demand",
        "record", "benefit", "expansion", "boost",
        "success", "rise", "opportunity"
    ],
    "Negative": [
        "loss", "decline", "fall", "crisis",
        "shortage", "delay", "debt", "damage",
        "concern", "drop", "crash"
    ],
    "Neutral": [
        "announced", "launched", "reported",
        "meeting", "plans", "organised", "scheduled"
    ],
}


def count_matches(text, keywords):
    text = text.lower()

    return sum(
        1 for word in keywords
        if re.search(
            r"\b" + re.escape(word) + r"\b",
            text
        )
    )


def main():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        articles = json.load(file)

    print("=" * 65)
    print("SANKRANTI / PONGAL NEWS SUMMARY")
    print("=" * 65)

    print("Total articles:", len(articles))

    # 1. State-wise count
    state_counts = Counter(
        article.get("state", "Unknown")
        for article in articles
    )

    print("\n1. STATE-WISE ARTICLE COUNT")

    for state, count in state_counts.items():
        print(state, ":", count)

    # 2. Category classification
    category_counts = Counter()

    # 3. Sentiment keyword matches
    sentiment_counts = Counter()

    missing_description = 0
    missing_date = 0

    for article in articles:

        text = (
            article.get("title", "")
            + " "
            + article.get("description", "")
        ).lower()

        for category, keywords in CATEGORIES.items():

            if count_matches(text, keywords) > 0:
                category_counts[category] += 1

        positive = count_matches(
            text, SENTIMENT_KEYWORDS["Positive"]
        )

        negative = count_matches(
            text, SENTIMENT_KEYWORDS["Negative"]
        )

        neutral = count_matches(
            text, SENTIMENT_KEYWORDS["Neutral"]
        )

        if positive > negative:
            sentiment_counts["Positive keyword signal"] += 1

        elif negative > positive:
            sentiment_counts["Negative keyword signal"] += 1

        elif positive == 0 and negative == 0:
            sentiment_counts["No clear keyword signal"] += 1

        else:
            sentiment_counts["Mixed keyword signal"] += 1

        if not article.get("description"):
            missing_description += 1

        if not article.get("published_date"):
            missing_date += 1

    print("\n2. BUSINESS CATEGORY MATCHES")

    for category, count in category_counts.most_common():
        print(category, ":", count)

    print("\n3. KEYWORD-BASED SENTIMENT SIGNALS")

    for sentiment, count in sentiment_counts.items():
        print(sentiment, ":", count)

    print("\n4. DATA QUALITY")

    print("Missing descriptions:", missing_description)
    print("Missing dates:", missing_date)

    print("\nIMPORTANT:")
    print(
        "Keyword signals are not actual sentiment analysis."
    )
    print(
        "Articles must be reviewed before assigning final sentiment."
    )

    print("\nSUMMARY COMPLETED")


if __name__ == "__main__":
    main()
