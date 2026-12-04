
import json
import os
import streamlit as st
import plotly.graph_objects as go

# =========================================================
# CONFIGURATION
# =========================================================

FILE = "final_sankranthi_report.json"

st.set_page_config(
    page_title="Sankranthi & Pongal Sentiment Dashboard",
    page_icon="🌾",
    layout="wide"
)

# =========================================================
# LOAD DATA
# =========================================================

if not os.path.exists(FILE):
    st.error(f"{FILE} not found. Run create_final_report.py first.")
    st.stop()

try:
    with open(FILE, "r", encoding="utf-8") as f:
        report = json.load(f)
except json.JSONDecodeError:
    st.error("The JSON report contains invalid JSON.")
    st.stop()
except Exception as e:
    st.error(f"Unable to load report: {e}")
    st.stop()

states = report.get("states", {})
review_articles = report.get("articles_requiring_verification", [])
excluded_articles = report.get("excluded_articles", [])

# =========================================================
# THEME
# =========================================================

st.markdown("""
<style>
.stApp {
    background-color: #16002E;
    color: white;
}

section[data-testid="stSidebar"] {
    background-color: #240046;
}

div[data-testid="stMetric"] {
    background-color: #5A189A;
    padding: 18px;
    border-radius: 12px;
}

h1, h2, h3 {
    color: #E0AAFF;
}

.stCaption {
    color: #D0B3E8;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# HEADER
# =========================================================

st.title("🌾 Sankranthi & Pongal 2027")

st.subheader("South India Business and Sentiment Analysis")

st.info(
    "Preliminary pre-festival analysis. "
    "Data collected up to December 4, 2026. "
    "This does not represent actual January 2027 festival outcomes."
)

# =========================================================
# SIDEBAR FILTER
# =========================================================

st.sidebar.title("Dashboard Filters")

state_names = list(states.keys())

selected_state = st.sidebar.selectbox(
    "Select State",
    ["All States"] + state_names
)

# =========================================================
# KPI METRICS
# =========================================================

total_articles = report.get("total_unique_input_articles", 0)
included = report.get("included_article_records", 0)
excluded = report.get("excluded_unrelated_articles", 0)
review_count = len(review_articles)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Unique Articles", total_articles)
c2.metric("Included Records", included)
c3.metric("Need Verification", review_count)
c4.metric("Excluded Articles", excluded)

st.divider()

# =========================================================
# STATE-WISE ARTICLE DISTRIBUTION
# =========================================================

st.header("1. State-wise Article Distribution")

state_data = []

for state, details in states.items():
    state_data.append({
        "state": state,
        "articles": details.get("total_articles", 0)
    })

fig = go.Figure()

fig.add_trace(
    go.Bar(
        x=[item["state"] for item in state_data],
        y=[item["articles"] for item in state_data],
        text=[item["articles"] for item in state_data],
        textposition="auto"
    )
)

fig.update_layout(
    title="Article Records by State",
    xaxis_title="State",
    yaxis_title="Number of Article Records",
    template="plotly_dark",
    height=420
)

st.plotly_chart(fig, width="stretch")

st.divider()

# =========================================================
# SENTIMENT ANALYSIS
# =========================================================

st.header("2. Sentiment Analysis")

if selected_state == "All States":
    sentiment_states = states
else:
    sentiment_states = {
        selected_state: states[selected_state]
    }

for state, details in sentiment_states.items():

    st.subheader(state)

    col1, col2 = st.columns(2)

    business = details.get("business_sentiment", {})
    public = details.get("public_sentiment", {})

    # BUSINESS SENTIMENT

    with col1:

        st.markdown("**Business Sentiment**")

        if business:

            fig_business = go.Figure(
                go.Bar(
                    x=list(business.keys()),
                    y=list(business.values()),
                    text=list(business.values()),
                    textposition="auto"
                )
            )

            fig_business.update_layout(
                template="plotly_dark",
                height=320,
                title="Business Sentiment"
            )

            st.plotly_chart(
                fig_business,
                width="stretch",
                key=f"business_{state}"
            )

        else:
            st.text("No business sentiment data available.")

    # PUBLIC SENTIMENT

    with col2:

        st.markdown("**Public Sentiment**")

        if public:

            fig_public = go.Figure(
                go.Bar(
                    x=list(public.keys()),
                    y=list(public.values()),
                    text=list(public.values()),
                    textposition="auto"
                )
            )

            fig_public.update_layout(
                template="plotly_dark",
                height=320,
                title="Public Sentiment"
            )

            st.plotly_chart(
                fig_public,
                width="stretch",
                key=f"public_{state}"
            )

        else:
            st.text("No public sentiment data available.")

    # FESTIVAL RELEVANCE

    st.markdown("**Festival Relevance**")

    relevance = details.get("festival_relevance", {})

    if relevance:

        fig_relevance = go.Figure(
            go.Pie(
                labels=list(relevance.keys()),
                values=list(relevance.values()),
                hole=0.45
            )
        )

        fig_relevance.update_layout(
            template="plotly_dark",
            height=350
        )

        st.plotly_chart(
            fig_relevance,
            width="stretch",
            key=f"relevance_{state}"
        )

    else:
        st.text("No festival relevance data available.")

    st.divider()

# =========================================================
# ARTICLE DETAILS
# =========================================================

st.header("3. Article Details")

displayed_articles = []

if selected_state == "All States":

    for state, details in states.items():

        for article in details.get("articles", []):

            row = dict(article)
            row["dashboard_state"] = state

            displayed_articles.append(row)

else:

    for article in states[selected_state].get("articles", []):

        row = dict(article)
        row["dashboard_state"] = selected_state

        displayed_articles.append(row)

if displayed_articles:

    for i, article in enumerate(displayed_articles, start=1):

        title = article.get("title", "Untitled article")

        with st.expander(f"{i}. {title}"):

            st.text(
                f"State: {article.get('dashboard_state', '')}"
            )

            st.text(
                f"Category: {article.get('category', '')}"
            )

            st.text(
                f"Business Sentiment: {article.get('business_sentiment', '')}"
            )

            st.text(
                f"Public Sentiment: {article.get('public_sentiment', '')}"
            )

            st.text(
                f"Festival Relevance: {article.get('festival_relevance', '')}"
            )

            st.text(
                f"Business Impact: {article.get('business_impact', '')}"
            )

            st.text(
                f"Reason: {article.get('reason', '')}"
            )

            url = article.get("url", "")

            if url and isinstance(url, str) and url.startswith(("https://", "http://")):
                st.markdown(f"[Open Article]({url})")

else:

    st.warning("No article records available for this selection.")

st.divider()

# =========================================================
# MANUAL REVIEW
# =========================================================

st.header("4. Articles Requiring Verification")

st.text(
    "These articles should not be treated as confirmed state-level evidence."
)

if review_articles:

    for i, article in enumerate(review_articles, start=1):

        with st.expander(
            f"{i}. {article.get('title', 'Untitled article')}"
        ):

            st.text(
                f"Validation status: {article.get('validation_status', '')}"
            )

            st.text(
                f"Original state: {article.get('original_matched_states', [])}"
            )

            st.text(
                f"Detected states: {article.get('validated_states', [])}"
            )

            st.text(
                f"Reason: {article.get('validation_reason', '')}"
            )

else:

    st.success("No articles are currently awaiting verification.")

st.divider()

# =========================================================
# EXCLUDED ARTICLES
# =========================================================

st.header("5. Excluded Articles")

with st.expander("View Excluded Articles"):

    if excluded_articles:

        for article in excluded_articles:

            if isinstance(article, dict):
                st.text(article.get("title", "Untitled article"))
            else:
                st.text(str(article))

    else:

        st.text("No excluded articles available.")

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "Project: South India Sankranthi / Pongal 2027 "
    "| Preliminary research dashboard"
)

st.caption(
    "Sentiment classifications are model-generated and require "
    "human validation. Insufficient Evidence is not a negative sentiment."
)
