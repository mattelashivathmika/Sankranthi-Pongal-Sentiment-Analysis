
import json
import csv

INPUT_FILE = "recent_business_news.json"

OUTPUT_JSON = "validated_regional_business_news.json"
OUTPUT_CSV = "validated_regional_business_news.csv"

# Keep one Tamara article and exclude the duplicate announcement.
VALIDATED_ARTICLES = {
    "Tamara Leisure invests": {
        "corrected_states": ["Kerala"],
        "business_signal": "Tourism investment and new accommodation",
        "signal_type": "Positive business activity",
        "festival_relevance": "Indirect context",
    },
    "Air India to introduce Premium Economy": {
        "corrected_states": ["Karnataka"],
        "business_signal": "Improved air connectivity and travel services",
        "signal_type": "Positive business activity",
        "festival_relevance": "Indirect context",
    },
    "Away AI raises": {
        "corrected_states": ["Karnataka"],
        "business_signal": "Startup funding and business expansion",
        "signal_type": "Positive business activity",
        "festival_relevance": "Indirect context",
    },
    "Liquor firms seek clearance": {
        "corrected_states": ["Telangana"],
        "business_signal": "Delayed payments and business cash-flow concerns",
        "signal_type": "Business risk signal",
        "festival_relevance": "Not established",
    },
    "Kokoro opens its fourth Bengaluru outlet": {
        "corrected_states": ["Karnataka"],
        "business_signal": "Restaurant outlet expansion",
        "signal_type": "Positive business activity",
        "festival_relevance": "Indirect context",
    },
    "90-key Taj Hampi Resort": {
        "corrected_states": ["Karnataka"],
        "business_signal": "New hotel opening and tourism capacity",
        "signal_type": "Positive business activity",
        "festival_relevance": "Indirect context",
    },
}


def main():

    # Read the recent news collection.
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        articles = json.load(file)

    validated = []
    seen_urls = set()

    for article in articles:

        title = article.get("title", "")
        link = article.get("link", "")

        # Find the manually reviewed article.
        review = None

        for title_key, details in VALIDATED_ARTICLES.items():
            if title_key.lower() in title.lower():
                review = details
                break

        if review is None:
            continue

        # Avoid duplicate URLs.
        if link and link in seen_urls:
            continue

        if link:
            seen_urls.add(link)

        cleaned_article = {
            "title": title,
            "published_date": article.get("published_date", ""),
            "source": article.get("source", ""),
            "link": link,
            "description": article.get("description", ""),
            "matched_states": review["corrected_states"],
            "business_signal": review["business_signal"],
            "signal_type": review["signal_type"],
            "festival_relevance": review["festival_relevance"],
            "sentiment": "not_assessed",
            "sentiment_reason": (
                "This article provides business activity evidence, "
                "not direct Sankranthi consumer or public sentiment."
            ),
        }

        validated.append(cleaned_article)

    # Save validated JSON.
    with open(OUTPUT_JSON, "w", encoding="utf-8") as file:
        json.dump(validated, file, indent=4, ensure_ascii=False)

    # Save validated CSV.
    if validated:
        fieldnames = list(validated[0].keys())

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

            for article in validated:
                row = article.copy()
                row["matched_states"] = ", ".join(
                    row["matched_states"]
                )
                writer.writerow(row)

    # Print summary.
    print("=" * 60)
    print("VALIDATED REGIONAL BUSINESS NEWS")
    print("=" * 60)

    print("Validated business developments:", len(validated))

    state_counts = {}

    for article in validated:
        for state in article["matched_states"]:
            state_counts[state] = state_counts.get(state, 0) + 1

    print("\nSTATE-WISE COUNTS:")

    for state, count in state_counts.items():
        print(state, ":", count)

    print("\nBUSINESS SIGNAL COUNTS:")

    signal_counts = {}

    for article in validated:
        signal = article["signal_type"]
        signal_counts[signal] = signal_counts.get(signal, 0) + 1

    for signal, count in signal_counts.items():
        print(signal, ":", count)

    print("\nSaved files:")
    print(OUTPUT_JSON)
    print(OUTPUT_CSV)

    print("\nPROCESS COMPLETED")


if __name__ == "__main__":
    main()
