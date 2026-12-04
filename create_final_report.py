
import json
import csv
import os
from collections import Counter

INPUT_FILE = "validated_state_articles.json"

OUTPUT_JSON = "final_sankranthi_report.json"
OUTPUT_CSV = "final_sankranthi_report.csv"

STATES = [
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Kerala",
    "Karnataka"
]

EXCLUDED_TITLES = [
    "5 Harvest Festivals Around the World",
    "Pastor's Viewpoint: Why November is a month of gratitude",
    "East Singhbhum: Sohrai Festival Preparations"
]

# Articles we have identified as needing more verification
UNCERTAIN_TITLES = [
    "Sankranti Train Ticket Bookings to Begin on November 14",
    "Sankranthi 2027: Naga Vamsi bringing MAD Juniors",
    "Pocket Rockets Release Plans Changed",
    "Two held for selling banned Chinese manja",
    "Cong govt plans subsidised grocery scheme",
    "Ajith Kumar's Racing Documentary Gladiators",
    "Partner locks Sankranti release"
]


def load_json(filename):

    if not os.path.exists(filename):
        raise FileNotFoundError(filename + " not found.")

    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)


def get_sentiment_counts(articles, field):

    counts = Counter()

    for article in articles:

        value = article.get(field, "Insufficient Evidence")

        if isinstance(value, str):
            counts[value] += 1
        else:
            counts["Insufficient Evidence"] += 1

    return dict(counts)


def main():

    print("=" * 70)
    print("FINAL SANKRANTHI / PONGAL REPORT")
    print("=" * 70)

    articles = load_json(INPUT_FILE)

    state_report = {}

    included_articles = []
    excluded_articles = []
    review_articles = []

    for article in articles:

        title = article.get("title", "Untitled article")

        # Exclude unrelated articles
        if any(name.lower() in title.lower()
               for name in EXCLUDED_TITLES):

            excluded_articles.append(article)
            continue

        # Keep uncertain articles separate
        if any(name.lower() in title.lower()
               for name in UNCERTAIN_TITLES):

            review_articles.append(article)
            continue

        assigned_states = article.get("validated_states", [])

        if not assigned_states:

            review_articles.append(article)
            continue

        included_articles.append(article)

        for state in assigned_states:

            if state not in STATES:
                continue

            if state not in state_report:
                state_report[state] = []

            state_report[state].append(article)

    # Ensure all five states appear in the report
    for state in STATES:

        if state not in state_report:
            state_report[state] = []

    # Build final state summaries
    final_states = {}

    for state in STATES:

        state_articles = state_report[state]

        business_counts = get_sentiment_counts(
            state_articles,
            "business_sentiment"
        )

        public_counts = get_sentiment_counts(
            state_articles,
            "public_sentiment"
        )

        relevance_counts = get_sentiment_counts(
            state_articles,
            "festival_relevance"
        )

        final_states[state] = {
            "total_articles": len(state_articles),
            "business_sentiment": business_counts,
            "public_sentiment": public_counts,
            "festival_relevance": relevance_counts,
            "articles": state_articles
        }

    final_report = {
        "project": "South India Sankranthi and Pongal Sentiment Analysis",
        "festival_year": 2027,
        "data_period": "Pre-festival data collected up to December 4, 2026",
        "data_note": (
            "This is a preliminary pre-festival analysis. "
            "It does not represent actual January 2027 festival outcomes."
        ),
        "total_unique_input_articles": len(articles),
        "included_article_records": len(included_articles),
        "excluded_unrelated_articles": len(excluded_articles),
        "articles_requiring_verification": len(review_articles),
        "states": final_states,
        "excluded_articles": excluded_articles,
        "articles_requiring_verification": review_articles
    }

    # Save JSON
    with open(
        OUTPUT_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            final_report,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Save CSV
    csv_fields = [
        "state",
        "title",
        "url",
        "category",
        "business_sentiment",
        "public_sentiment",
        "festival_relevance",
        "business_impact",
        "confidence",
        "reason"
    ]

    with open(
        OUTPUT_CSV,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=csv_fields
        )

        writer.writeheader()

        for state in STATES:

            for article in state_report[state]:

                writer.writerow({
                    "state": state,
                    "title": article.get("title", ""),
                    "url": article.get("url", ""),
                    "category": article.get("category", ""),
                    "business_sentiment": article.get(
                        "business_sentiment", ""
                    ),
                    "public_sentiment": article.get(
                        "public_sentiment", ""
                    ),
                    "festival_relevance": article.get(
                        "festival_relevance", ""
                    ),
                    "business_impact": article.get(
                        "business_impact", ""
                    ),
                    "confidence": article.get("confidence", ""),
                    "reason": article.get("reason", "")
                })

    # Final summary
    print("\nFINAL REPORT SUMMARY")

    print("Unique input articles:", len(articles))
    print("Included article records:", len(included_articles))
    print("Excluded articles:", len(excluded_articles))
    print("Articles needing verification:", len(review_articles))

    print("\nSTATE-WISE SUMMARY")

    for state in STATES:

        print(
            state,
            ":",
            len(state_report[state]),
            "article records"
        )

    print("\nOUTPUT FILES")
    print(OUTPUT_JSON)
    print(OUTPUT_CSV)

    print("\nFINAL REPORT CREATED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
