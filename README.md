# Sankranthi & Pongal Sentiment Analysis

## Project Overview
This project analyzes festival-related cultural, business, and agricultural trends during the Sankranthi and Pongal season across five South Indian states.

It collects news articles and agricultural market arrival data, applies AI-based sentiment analysis using Google Gemini, and presents the results through an interactive Streamlit dashboard.

## States Covered
- Andhra Pradesh
- Telangana
- Tamil Nadu
- Kerala
- Karnataka

## Project Objectives
- Collect Sankranthi and Pongal-related news.
- Analyze business and public sentiment.
- Collect agricultural market arrival data.
- Perform state-wise sentiment analysis.
- Visualize insights through an interactive dashboard.

## Technologies Used
- Python
- Google Gemini AI
- LangChain
- Streamlit
- Plotly
- SQLite / JSON / CSV
- RSS Feeds
- AGMARKNET API

## Project Workflow
1. Collect festival-related and regional business news.
2. Collect agricultural market arrival data.
3. Clean and validate collected information.
4. Use Gemini AI for sentiment analysis.
5. Generate state-wise reports.
6. Display insights using a Streamlit dashboard.

## Key Features
- Automated news collection.
- AI-powered sentiment classification.
- State-wise analysis across five South Indian states.
- Agricultural market data collection.
- Business and public sentiment analysis.
- Interactive dashboard and reports.

## Project Outputs
The project generates:
- JSON and CSV datasets.
- Festival sentiment analysis results.
- Regional business news reports.
- State-wise sentiment reports.
- Interactive Streamlit dashboard.

## How to Run the Project

### 1. Clone the repository
```bash
git clone https://github.com/mattelashivathmika/Sankranthi-Pongal-Sentiment-Analysis.git
```

### 2. Open the project folder
```bash
cd Sankranthi-Pongal-Sentiment-Analysis
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure your API key
Create a `.env` file in the project folder and add your Gemini API key using the environment variable name expected by the project.

Do not upload your `.env` file or API key to GitHub.

### 5. Run the dashboard
```bash
streamlit run dashboard.py
```

## Important Note
The collected data represents the pre-festival analysis and available information at the time of collection. It should not be interpreted as actual post-festival outcomes or as a representative survey of public opinion.

## Future Enhancements
- Expand news source coverage.
- Improve regional language sentiment analysis.
- Add more agricultural and market indicators.
- Improve dashboard visualizations.
- Include post-festival trend comparisons.

## Author
**Shivathmika Matla**

