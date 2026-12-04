
import json
import csv
import os
from collections import Counter


# ============================================================
# CONFIGURATION
# ============================================================

INPUT_FILE = "festival_sentiment_results.json"

OUTPUT_JSON = "state_wise_sentiment_summary.json"
OUTPUT_CSV = "state_wise_sentiment_summary.csv"
UNASSIGNED_FILE = "unassigned_articles.json"

STATES = [
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Kerala",
    "Karnataka"
]

STATE_ALIASES = {
    "Andhra Pradesh": [
        "andhra pradesh",
        "andhra",
        "amaravati",
        "visakhapatnam",
        "vijayawada",
        "tirupati"
    ],
    "Telangana": [
        "telangana",
        "hyderabad",
        "warangal",
        "karimnagar",
        "nizamabad"
    ],
    "Tamil Nadu": [
        "tamil nadu",
        "tamilnadu",
        "chennai",
        "salem",
        "madurai",
        "coimbatore",
        "tiruchirappalli"
    ],
    "Kerala": [
        "kerala",
        "keralam",
        "kochi",
        "alleppey",
        "alappuzha",
        "thiruvananthapuram",
        "kozhikode"
    ],
    "Karnataka": [
        "karnataka",
        "bengaluru",
        "bangalore",
        "mysuru",
        "mysore",
        "hampi",
        "mangaluru"
    ]
}

VALID_SENTIMENTS = [
    "Positive",
    "Negative",
    "Neutral",
    "Mixed",
    "Insufficient Evidence"
]

VALID_RELEVANCE = [
    "High",
    "Medium",
    "Low",
    "Not Relevant",
    "Insufficient Evidence"
]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def safe_text(value):

    if value is None:
        return ""

    if isinstance(value, list):
        return " ".join(safe_text(item) for item in value)

    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)

    return str(value)


def normalize_category(value, valid_values, default):

    value = safe_text(value).strip()

    for valid in valid_values:
        if value.lower() == valid.lower():
            return valid

    return default


def find_states(article):

    """
    First use the state information already collected
    in the article. If unavailable, check article text
    for known state and city names.
    """

    state_fields = [
        "matched_states",
        "states",
        "state",
        "search_state",
        "region"
    ]

    state_text = ""

    for field in state_fields:

        value = article.get(field)

        if value:
            state_text += " " + safe_text(value)

    found_states = []

    # Match state information from the collected fields.
    for state in STATES:

        aliases = STATE_ALIASES[state]

        for alias in aliases:

            if alias in state_text.lower():
                found_states.append(state)
                break

    # If state information is missing, use article details
    # as a fallback. This is a keyword-based estimate.
    if not found_states:

        article_text = " ".join([
            safe_text(article.get("title")),
            safe_text(article.get("description")),
            safe_text(article.get("source"))
        ]).lower()

        for state in STATES:

            for alias in STATE_ALIASES[state]:

                if alias in article_text:
                    found_states.append(state)
                    break

    return list(dict.fromkeys(found_states))


def get_article_title(article):

    return safe_text(
        article.get("title") or "Untitled article"
    )


# ============================================================
# INITIALIZE STATE SUMMARIES
# ============================================================

def create_empty_summary():

    return {
        "total_articles": 0,

        "successful_analyses": 0,
        "failed_analyses": 0,

        "festival_relevance": {
            "High": 0,
            "Medium": 0,
            "Low": 0,
            "Not Relevant": 0,
            "Insufficient Evidence": 0
        },

        "business_sentiment": {
            "Positive": 0,
            "Negative": 0,
            "Neutral": 0,
            "Mixed": 0,
            "Insufficient Evidence": 0
        },

        "public_sentiment": {
            "Positive": 0,
            "Negative": 0,
            "Neutral": 0,
            "Mixed": 0,
            "Insufficient Evidence": 0
        },

        "festival_relevant_articles": 0,

        "positive_business_articles": [],
        "negative_business_articles": [],

        "article_titles": []
    }


# ============================================================
# MAIN ANALYSIS
# ============================================================

def main():

    print("=" * 70)
    print("STATE-WISE SANKRANTHI / PONGAL SENTIMENT ANALYSIS")
    print("=" * 70)

    # Check input file
    if not os.path.exists(INPUT_FILE):

        raise FileNotFoundError(
            INPUT_FILE + " was not found. "
            "Keep both Python files and the JSON input "
            "in the same project folder."
        )

    # Load articles
    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        articles = json.load(file)

    if not isinstance(articles, list):

        raise ValueError(
            "The input JSON must contain a list of articles."
        )

    print("\nTotal input articles:", len(articles))

    # Create empty summary for every state
    summaries = {
        state: create_empty_summary()
        for state in STATES
    }

    unassigned_articles = []

    assigned_count = 0

    # ========================================================
    # PROCESS EACH ARTICLE
    # ========================================================

    for index, article in enumerate(articles, start=1):

        title = get_article_title(article)

        matched_states = find_states(article)

        status = safe_text(
            article.get("analysis_status")
        ).strip()

        business = normalize_category(
            article.get("business_sentiment"),
            VALID_SENTIMENTS,
            "Insufficient Evidence"
        )

        public = normalize_category(
            article.get("public_sentiment"),
            VALID_SENTIMENTS,
            "Insufficient Evidence"
        )

        relevance = normalize_category(
            article.get("festival_relevance"),
            VALID_RELEVANCE,
            "Insufficient Evidence"
        )

        print(
            f"\nArticle {index}/{len(articles)}: {title}"
        )

        if not matched_states:

            print("State: Not identified")

            unassigned_articles.append({
                "title": title,
                "reason": "No matching state information found",
                "original_article": article
            })

            continue

        print("Matched states:", ", ".join(matched_states))

        # An article may be associated with more than one state.
        # It is counted once within each matched state.
        for state in matched_states:

            summary = summaries[state]

            summary["total_articles"] += 1
            summary["article_titles"].append(title)

            if status == "Success":
                summary["successful_analyses"] += 1
            else:
                summary["failed_analyses"] += 1

            summary["business_sentiment"][business] += 1

            summary["public_sentiment"][public] += 1

            summary["festival_relevance"][relevance] += 1

            if relevance in ["High", "Medium"]:
                summary["festival_relevant_articles"] += 1

            if business == "Positive":
                summary["positive_business_articles"].append(title)

            elif business == "Negative":
                summary["negative_business_articles"].append(title)

        assigned_count += 1

    # ========================================================
    # CREATE FINAL REPORT
    # ========================================================

    print("\n" + "=" * 70)
    print("FINAL STATE-WISE SUMMARY")
    print("=" * 70)

    for state in STATES:

        summary = summaries[state]

        print("\nSTATE:", state)

        print(
            "Total articles:",
            summary["total_articles"]
        )

        print(
            "Festival-relevant articles:",
            summary["festival_relevant_articles"]
        )

        print(
            "Business sentiment:",
            summary["business_sentiment"]
        )

        print(
            "Public sentiment:",
            summary["public_sentiment"]
        )

        print(
            "Festival relevance:",
            summary["festival_relevance"]
        )

    # ========================================================
    # SAVE JSON REPORT
    # ========================================================

    with open(
        OUTPUT_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summaries,
            file,
            indent=4,
            ensure_ascii=False
        )

    # ========================================================
    # SAVE CSV REPORT
    # ========================================================

    csv_rows = []

    for state in STATES:

        summary = summaries[state]

        row = {
            "state": state,
            "total_articles": summary["total_articles"],
            "successful_analyses": summary["successful_analyses"],
            "failed_analyses": summary["failed_analyses"],
            "festival_relevant_articles": summary[
                "festival_relevant_articles"
            ]
        }

        for sentiment, count in summary[
            "business_sentiment"
        ].items():

            row["business_" + sentiment.lower().replace(" ", "_")] = count

        for sentiment, count in summary[
            "public_sentiment"
        ].items():

            row["public_" + sentiment.lower().replace(" ", "_")] = count

        for relevance, count in summary[
            "festival_relevance"
        ].items():

            row["relevance_" + relevance.lower().replace(" ", "_")] = count

        csv_rows.append(row)

    if csv_rows:

        fieldnames = list(csv_rows[0].keys())

        with open(
            OUTPUT_CSV,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(csv_rows)

    # ========================================================
    # SAVE UNASSIGNED ARTICLES
    # ========================================================

    with open(
        UNASSIGNED_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            unassigned_articles,
            file,
            indent=4,
            ensure_ascii=False
        )

    # ========================================================
    # COMPLETION REPORT
    # ========================================================

    print("\n" + "=" * 70)
    print("PROCESSING COMPLETED")
    print("=" * 70)

    print("Total input articles:", len(articles))
    print("Articles assigned to at least one state:", assigned_count)
    print("Unassigned articles:", len(unassigned_articles))

    print("\nOUTPUT FILES:")

    print(OUTPUT_JSON)
    print(OUTPUT_CSV)
    print(UNASSIGNED_FILE)

    print("\nSTATE-WISE ANALYSIS COMPLETED SUCCESSFULLY!")


# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":
    main()
