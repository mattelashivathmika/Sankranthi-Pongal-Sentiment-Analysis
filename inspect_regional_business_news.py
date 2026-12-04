
import json
import re

INPUT_FILE = "regional_business_news.json"

OUTPUT_FILE = "regional_business_candidates.json"

KEYWORDS = {
    "Agriculture": [
        "agriculture", "farmer", "farmers", "harvest",
        "crop", "crops", "paddy", "rice", "sugarcane",
        "agri", "mandi", "commodity", "market price"
    ],

    "Food and Retail": [
        "food", "retail", "shopping", "consumer",
        "grocery", "supermarket", "sweet", "snacks",
        "food consumption", "food business", "restaurant"
    ],

    "Tourism and Hospitality": [
        "tourism", "tourist", "hotel", "resort",
        "hospitality", "travel", "visitor", "destination",
        "accommodation", "booking"
    ],

    "Festival Business": [
        "sankranti", "sankranthi", "pongal",
        "makar sankranti", "harvest festival",
        "festival season", "festive season",
        "festival shopping"
    ],

    "Business and Economy": [
        "investment", "business", "revenue", "sales",
        "growth", "market", "industry", "company",
        "expansion", "demand", "employment"
    ]
}


def find_categories(article):

    text = (
        article.get("title", "") + " " +
        article.get("description", "")
    ).lower()

    matched_categories = []

    for category, keywords in KEYWORDS.items():

        for keyword in keywords:

            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, text):

                matched_categories.append(category)
                break

    return matched_categories


# Load original dataset
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    articles = json.load(file)


candidates = []

print("=" * 65)
print("REGIONAL BUSINESS NEWS INSPECTION")
print("=" * 65)

print("Total collected articles:", len(articles))

for index, article in enumerate(articles, start=1):

    categories = find_categories(article)

    article["matched_categories"] = categories

    if categories:
        candidates.append(article)

    print("\n" + "-" * 65)
    print("ARTICLE:", index)
    print("State:", article.get("feed_state"))
    print("Title:", article.get("title"))
    print("Date:", article.get("published_date"))
    print("Categories:", categories if categories else "Needs manual review")


# Save candidate articles
with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        candidates,
        file,
        indent=4,
        ensure_ascii=False
    )


print("\n" + "=" * 65)
print("INSPECTION SUMMARY")
print("=" * 65)

print("Total articles:", len(articles))
print("Candidate articles:", len(candidates))
print("Saved file:", OUTPUT_FILE)

print("\nSTATE-WISE CANDIDATE COUNT:")

for state in [
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Kerala",
    "Karnataka"
]:

    count = sum(
        1 for article in candidates
        if article.get("feed_state") == state
    )

    print(state, ":", count)

print("\nINSPECTION COMPLETED")
