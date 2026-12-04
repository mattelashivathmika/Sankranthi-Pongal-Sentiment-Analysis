
import os
import json
import csv
import re
import time
from collections import Counter
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

API_KEY = (
    os.getenv("GOOGLE_API_KEY")
    or os.getenv("GEMINI_API_KEY")
)

INPUT_FILE = "festival_business_news.json"
OUTPUT_JSON = "festival_sentiment_results.json"
OUTPUT_CSV = "festival_sentiment_results.csv"

MODEL_NAME = "gemini-3.5-flash-lite"

# First test only ONE article.
# After the test succeeds, change this to None to process all.
TEST_LIMIT = None

REQUEST_DELAY = 2


# ============================================================
# CHECK API KEY
# ============================================================

if not API_KEY:
    raise ValueError(
        "Gemini API key not found. "
        "Check GOOGLE_API_KEY or GEMINI_API_KEY in your .env file."
    )


# ============================================================
# CONNECT TO GEMINI
# ============================================================

print("=" * 70)
print("SANKRANTHI / PONGAL SENTIMENT ANALYSIS")
print("=" * 70)

print("\nConnecting to Gemini...")

llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    google_api_key=API_KEY
)

print("Gemini connection initialized successfully!")


# ============================================================
# NORMALIZE GEMINI RESPONSE
# ============================================================

def normalize_response_content(content):
    """
    Gemini may return a string or a list of content blocks.
    Convert either format into plain text.
    """

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for item in content:

            if isinstance(item, str):
                text_parts.append(item)

            elif isinstance(item, dict):
                text_value = item.get("text", "")

                if isinstance(text_value, str):
                    text_parts.append(text_value)

        return "\n".join(text_parts)

    return str(content)


# ============================================================
# EXTRACT JSON FROM GEMINI RESPONSE
# ============================================================

def extract_json(content):

    response_text = normalize_response_content(content).strip()

    if not response_text:
        raise ValueError("Gemini returned an empty response.")

    # Remove Markdown code fences
    response_text = re.sub(
        r"^```(?:json)?\s*",
        "",
        response_text,
        flags=re.IGNORECASE
    )

    response_text = re.sub(
        r"\s*```$",
        "",
        response_text
    )

    # Find JSON object
    start = response_text.find("{")
    end = response_text.rfind("}")

    if start == -1 or end == -1 or end < start:
        raise ValueError(
            "No JSON object found in Gemini response: "
            + response_text[:500]
        )

    json_text = response_text[start:end + 1]

    return json.loads(json_text,strict=False)


# ============================================================
# SAFE VALUE CONVERSION
# ============================================================

def safe_text(value):

    if value is None:
        return ""

    if isinstance(value, list):
        return ", ".join(str(item) for item in value)

    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)

    return str(value)


# ============================================================
# CREATE ANALYSIS PROMPT
# ============================================================

def create_prompt(article):

    title = safe_text(article.get("title"))
    description = safe_text(article.get("description"))
    source = safe_text(article.get("source"))
    published_date = safe_text(
        article.get("published_date")
        or article.get("published")
        or article.get("pubDate")
    )
    url = safe_text(article.get("url"))

    state = safe_text(
        article.get("matched_states")
        or article.get("states")
        or article.get("state")
        or article.get("search_state")
    )

    category = safe_text(
        article.get("category")
        or article.get("categories")
    )

    prompt = f"""
You are a professional business and public sentiment analyst.

Analyze the following news article in the context of the
Sankranthi / Pongal festival expected in January 2027.

ARTICLE INFORMATION:

Title: {title}

Description: {description}

Source: {source}

Published Date: {published_date}

URL: {url}

Possible State / Region: {state}

Existing Category: {category}


IMPORTANT INSTRUCTIONS:

1. Do not invent information.
2. Use only the article information provided.
3. This article was collected during the pre-festival period.
4. Do not claim that it reports actual January 2027 festival outcomes.
5. Identify whether it is genuinely related to Sankranthi or Pongal.
6. A general business announcement is not automatically festival-related.
7. Separate business sentiment from public sentiment.
8. If there is insufficient evidence, use "Insufficient Evidence".
9. Do not treat a company's investment announcement as proof of
   positive public sentiment.
10. Do not assume public opinion from business news alone.
11. Keep the evidence concise and explain your reasoning.
12. Include the supplied article URL in the evidence where relevant.


RETURN ONLY ONE VALID JSON OBJECT.

Use exactly this structure:

{{
    "state": "State name or Unknown",
    "category": "Agriculture / Retail / Travel and Tourism / Food and Hospitality / Festival Business / Other",
    "festival_relevance": "High / Medium / Low / Not Relevant / Insufficient Evidence",
    "business_sentiment": "Positive / Negative / Neutral / Mixed / Insufficient Evidence",
    "public_sentiment": "Positive / Negative / Neutral / Mixed / Insufficient Evidence",
    "business_impact": "Short explanation of possible business impact",
    "evidence": "Evidence from the article, including its URL",
    "confidence": "High / Medium / Low",
    "reason": "Explain why you selected these classifications"
}}

Do not add Markdown code fences.
Do not add text before or after the JSON object.
"""

    return prompt


# ============================================================
# ANALYZE ONE ARTICLE
# ============================================================

def analyze_article(article):

    prompt = create_prompt(article)

    response = llm.invoke(
        [HumanMessage(content=prompt)]
    )

    result = extract_json(response.content)
    valid_sentiments = {
    "Positive",
    "Negative",
    "Neutral",
    "Mixed",
    "Insufficient Evidence"
}
    if result.get("public_sentiment") not in valid_sentiments:
        result["public_sentiment"] = "Insufficient Evidence"

    if result.get("business_sentiment") not in valid_sentiments:
        result["business_sentiment"] = "Insufficient Evidence"

    required_fields = [
        "state",
        "category",
        "festival_relevance",
        "business_sentiment",
        "public_sentiment",
        "business_impact",
        "evidence",
        "confidence",
        "reason"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(
                f"Gemini JSON response is missing field: {field}"
            )

    return result


# ============================================================
# SAVE JSON RESULTS
# ============================================================

def save_json(results):

    with open(
        OUTPUT_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )


# ============================================================
# SAVE CSV RESULTS
# ============================================================

def save_csv(results):

    if not results:
        return

    fieldnames = list(
        dict.fromkeys(
            key
            for record in results
            for key in record.keys()
        )
    )

    with open(
        OUTPUT_CSV,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )

        writer.writeheader()

        for record in results:

            csv_record = {}

            for key in fieldnames:
                value = record.get(key, "")

                if isinstance(value, (list, dict)):
                    value = json.dumps(
                        value,
                        ensure_ascii=False
                    )

                csv_record[key] = value

            writer.writerow(csv_record)


# ============================================================
# MAIN PROGRAM
# ============================================================

def main():

    print("\nLoading festival news articles...")

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"{INPUT_FILE} not found in the project folder."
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

    total_articles = len(articles)

    print("Total articles found:", total_articles)

    if TEST_LIMIT is not None:
        articles = articles[:TEST_LIMIT]
        print("TEST MODE: Processing only", len(articles), "article(s).")
    else:
        print("FULL MODE: Processing all articles.")

    results = []

    successful = 0
    failed = 0

    for index, article in enumerate(articles, start=1):

        print("\n" + "=" * 70)
        print(f"PROCESSING ARTICLE {index}/{len(articles)}")
        print("=" * 70)

        title = safe_text(article.get("title"))

        print("Title:", title)

        try:

            analysis = analyze_article(article)

            # Preserve the original article information
            # and add Gemini's analysis.
            record = dict(article)

            record.update(analysis)

            record["analysis_status"] = "Success"
            record["reason_for_failure"] = ""

            results.append(record)

            successful += 1

            print("\nANALYSIS SUCCESSFUL")
            print("State:", analysis.get("state"))
            print("Festival relevance:", analysis.get("festival_relevance"))
            print("Business sentiment:", analysis.get("business_sentiment"))
            print("Public sentiment:", analysis.get("public_sentiment"))

        except Exception as error:

            failed += 1

            print("\nANALYSIS FAILED")
            print("Error:", str(error))

            record = dict(article)

            record.update({
                "state": safe_text(
                    article.get("matched_states")
                    or article.get("states")
                    or article.get("state")
                    or "Unknown"
                ),
                "category": safe_text(article.get("category") or "Other"),
                "festival_relevance": "Insufficient Evidence",
                "business_sentiment": "Insufficient Evidence",
                "public_sentiment": "Insufficient Evidence",
                "business_impact": "Analysis could not be completed.",
                "evidence": "",
                "confidence": "Low",
                "reason": "Gemini analysis failed.",
                "analysis_status": "Failed",
                "reason_for_failure": str(error)
            })

            results.append(record)

        # Save after every article so progress is not lost.
        save_json(results)
        save_csv(results)

        if index < len(articles):
            time.sleep(REQUEST_DELAY)

    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    print("\n")
    print("=" * 70)
    print("FINAL SENTIMENT ANALYSIS SUMMARY")
    print("=" * 70)

    print("Articles available:", total_articles)
    print("Articles processed:", len(results))
    print("Successful analyses:", successful)
    print("Failed analyses:", failed)

    print("\nBUSINESS SENTIMENT:")

    business_counts = Counter(
        item.get("business_sentiment", "Unknown")
        for item in results
        if item.get("analysis_status") == "Success"
    )

    for sentiment, count in business_counts.items():
        print(sentiment, ":", count)

    print("\nPUBLIC SENTIMENT:")

    public_counts = Counter(
        item.get("public_sentiment", "Unknown")
        for item in results
        if item.get("analysis_status") == "Success"
    )

    for sentiment, count in public_counts.items():
        print(sentiment, ":", count)

    print("\nFESTIVAL RELEVANCE:")

    relevance_counts = Counter(
        item.get("festival_relevance", "Unknown")
        for item in results
        if item.get("analysis_status") == "Success"
    )

    for relevance, count in relevance_counts.items():
        print(relevance, ":", count)

    print("\nOUTPUT FILES:")
    print(OUTPUT_JSON)
    print(OUTPUT_CSV)

    print("\nPROCESS COMPLETED!")


# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":
    main()
