
import json
import csv
import os
import re
from collections import Counter


# ============================================================
# CONFIGURATION
# ============================================================

INPUT_FILE = "festival_sentiment_results.json"

OUTPUT_JSON = "validated_state_articles.json"
OUTPUT_CSV = "validated_state_articles.csv"
REVIEW_JSON = "articles_needing_manual_review.json"

STATES = [
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Kerala",
    "Karnataka"
]

# State names and their recognizable locations.
# These are clues for classification, not proof by themselves.
STATE_KEYWORDS = {
    "Andhra Pradesh": [
        "andhra pradesh",
        "visakhapatnam",
        "vizag",
        "vijayawada",
        "amaravati",
        "tirupati",
        "annamayya",
        "kailasagiri",
        "srikakulam",
        "kurnool",
        "nellore",
        "guntur",
        "kadapa"
    ],

    "Telangana": [
        "telangana",
        "hyderabad",
        "warangal",
        "karimnagar",
        "nizamabad",
        "khammam",
        "nalgonda",
        "secunderabad",
        "mmts"
    ],

    "Tamil Nadu": [
        "tamil nadu",
        "tamilnadu",
        "chennai",
        "salem",
        "madurai",
        "coimbatore",
        "tiruchirappalli",
        "trichy",
        "tirunelveli",
        "kanchipuram",
        "thanjavur",
        "pudukkottai"
    ],

    "Kerala": [
        "kerala",
        "keralam",
        "sabarimala",
        "kochi",
        "alleppey",
        "alappuzha",
        "thiruvananthapuram",
        "trivandrum",
        "kozhikode",
        "calicut",
        "wayanad",
        "thrissur",
        "ernakulam",
        "kollam",
        "palakkad"
    ],

    "Karnataka": [
        "karnataka",
        "bengaluru",
        "bangalore",
        "mysuru",
        "mysore",
        "hampi",
        "mangaluru",
        "mangalore",
        "hubballi",
        "hubli",
        "belagavi",
        "shivamogga",
        "tumakuru"
    ]
}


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


def contains_keyword(text, keyword):

    pattern = r"(?<![a-z])" + re.escape(keyword) + r"(?![a-z])"

    return re.search(pattern, text, flags=re.IGNORECASE) is not None


def normalize_url(url):

    url = safe_text(url).strip().lower()

    if not url:
        return ""

    # Remove common tracking parameters
    url = url.split("?")[0].split("#")[0]

    return url.rstrip("/")


def get_article_text(article):

    fields = [
        "title",
        "description",
        "summary",
        "content",
        "url"
    ]

    parts = []

    for field in fields:
        value = article.get(field)

        if value:
            parts.append(safe_text(value))

    return " ".join(parts).lower()


def get_original_states(article):

    fields = [
        "matched_states",
        "states",
        "state",
        "search_state"
    ]

    original = []

    for field in fields:

        value = article.get(field)

        if isinstance(value, list):
            original.extend(safe_text(item) for item in value)

        elif value:
            original.append(safe_text(value))

    return list(dict.fromkeys(original))


# ============================================================
# DETECT STATE FROM ARTICLE CONTENT
# ============================================================

def detect_states(article):

    text = get_article_text(article)

    detected = []
    evidence = {}

    for state, keywords in STATE_KEYWORDS.items():

        matched_keywords = []

        for keyword in keywords:

            if contains_keyword(text, keyword):
                matched_keywords.append(keyword)

        if matched_keywords:

            detected.append(state)
            evidence[state] = matched_keywords

    return detected, evidence


# ============================================================
# ARTICLE IDENTIFICATION
# ============================================================

def get_article_title(article):

    return safe_text(
        article.get("title") or "Untitled article"
    )


def get_duplicate_key(article):

    url = normalize_url(article.get("url"))

    if url:
        return "URL:" + url

    title = get_article_title(article).strip().lower()

    return "TITLE:" + re.sub(r"\s+", " ", title)


# ============================================================
# MAIN VALIDATION
# ============================================================

def main():

    print("=" * 70)
    print("STATE ASSIGNMENT VALIDATION")
    print("=" * 70)

    if not os.path.exists(INPUT_FILE):

        raise FileNotFoundError(
            INPUT_FILE + " not found in project folder."
        )

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        articles = json.load(file)

    if not isinstance(articles, list):

        raise ValueError(
            "Input JSON must contain a list of articles."
        )

    print("\nOriginal articles:", len(articles))

    validated = []
    review_articles = []

    seen = set()
    duplicate_count = 0

    # ========================================================
    # CHECK EACH ARTICLE
    # ========================================================

    for index, article in enumerate(articles, start=1):

        title = get_article_title(article)

        print("\n" + "-" * 65)
        print("ARTICLE:", index)
        print("TITLE:", title)

        duplicate_key = get_duplicate_key(article)

        # Remove duplicate URL/title records
        if duplicate_key in seen:

            duplicate_count += 1

            print("STATUS: DUPLICATE - SKIPPED")

            continue

        seen.add(duplicate_key)

        original_states = get_original_states(article)

        detected_states, evidence = detect_states(article)

        record = dict(article)

        record["original_matched_states"] = original_states

        record["validated_states"] = detected_states

        record["state_evidence"] = evidence

        # Flag articles that need human checking
        if len(detected_states) == 0:

            record["validation_status"] = "Needs Manual Review"

            record["validation_reason"] = (
                "No supported state location found in article text."
            )

            review_articles.append(record)

            print("STATUS: NEEDS MANUAL REVIEW")

        elif len(detected_states) > 1:

            record["validation_status"] = "Multiple States - Review"

            record["validation_reason"] = (
                "Article contains location clues for multiple states."
            )

            review_articles.append(record)

            print("STATUS: MULTIPLE STATES - REVIEW")

        else:

            record["validation_status"] = "State Identified"

            record["validation_reason"] = (
                "One state identified using article text."
            )

            print("VALIDATED STATE:", detected_states[0])

        print("Original state:", original_states)
        print("Detected states:", detected_states)
        print("Evidence:", evidence)

        validated.append(record)

    # ========================================================
    # SAVE VALIDATED JSON
    # ========================================================

    with open(
        OUTPUT_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            validated,
            file,
            indent=4,
            ensure_ascii=False
        )

    # ========================================================
    # SAVE CSV
    # ========================================================

    csv_fields = [
        "title",
        "url",
        "original_matched_states",
        "validated_states",
        "state_evidence",
        "validation_status",
        "validation_reason",
        "business_sentiment",
        "public_sentiment",
        "festival_relevance"
    ]

    with open(
        OUTPUT_CSV,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=csv_fields,
            extrasaction="ignore"
        )

        writer.writeheader()

        for article in validated:

            row = {}

            for field in csv_fields:

                value = article.get(field, "")

                if isinstance(value, (list, dict)):
                    value = json.dumps(
                        value,
                        ensure_ascii=False
                    )

                row[field] = value

            writer.writerow(row)

    # ========================================================
    # SAVE MANUAL REVIEW FILE
    # ========================================================

    with open(
        REVIEW_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            review_articles,
            file,
            indent=4,
            ensure_ascii=False
        )

    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    status_counts = Counter(
        article["validation_status"]
        for article in validated
    )

    state_counts = Counter()

    for article in validated:

        for state in article["validated_states"]:
            state_counts[state] += 1

    print("\n")
    print("=" * 70)
    print("FINAL VALIDATION SUMMARY")
    print("=" * 70)

    print("Original articles:", len(articles))
    print("Unique articles:", len(validated))
    print("Duplicate articles removed:", duplicate_count)

    print("\nVALIDATION STATUS:")

    for status, count in status_counts.items():
        print(status, ":", count)

    print("\nSTATE-WISE ARTICLE COUNTS:")

    for state in STATES:
        print(state, ":", state_counts[state])

    print("\nArticles requiring manual review:", len(review_articles))

    print("\nOUTPUT FILES:")
    print(OUTPUT_JSON)
    print(OUTPUT_CSV)
    print(REVIEW_JSON)

    print("\nVALIDATION PROCESS COMPLETED!")


# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":
    main()
