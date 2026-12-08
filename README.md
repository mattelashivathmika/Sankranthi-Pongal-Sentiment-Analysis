# Sankranthi & Pongal Sentiment Analysis

## Project Overview
This project performs AI-based sentiment analysis of Sankranthi and Pongal-related news across five South Indian states. It uses Google Gemini AI with LangChain to analyze cultural, business, agricultural, and festival-related information.

The project processes collected news articles and generates structured JSON and CSV reports.

## States Covered
- Andhra Pradesh
- Telangana
- Tamil Nadu
- Kerala
- Karnataka

## Project Objectives
- Collect regional Sankranthi and Pongal-related news.
- Identify festival-related business trends.
- Analyze business sentiment and public sentiment where evidence is available.
- Classify festival relevance.
- Generate structured state-wise analysis data.

## Technologies Used
- Python
- Google Gemini AI
- LangChain
- Python-dotenv
- JSON
- CSV
- RSS News Feeds

## Project Workflow
1. Collect festival-related and regional business news.
2. Store the collected articles in JSON and CSV formats.
3. Validate the collected news data.
4. Send article titles and available descriptions to Google Gemini using LangChain.
5. Classify business sentiment, public sentiment, and festival relevance.
6. Save the analysis results in JSON and CSV formats.

## Key Features
- Automated AI-based news sentiment analysis.
- Analysis across five South Indian states.
- Business sentiment classification.
- Evidence-based public sentiment classification.
- Festival relevance identification.
- Error handling and retry mechanism.
- JSON and CSV output generation.

## Project Files
- `analyze_festival_sentiment.py` – Main sentiment analysis program.
- `festival_business_news.json` – Collected news article dataset.
- `festival_business_news.csv` – News dataset in CSV format.
- `festival_sentiment_results.json` – Final sentiment analysis results.
- `festival_sentiment_results.csv` – Sentiment results in CSV format.
- `requirements.txt` – Required Python packages.

## How to Run the Project

### 1. Clone the repository
```bash
git clone https://github.com/mattelashivathmika/Sankranthi-Pongal-Sentiment-Analysis.git
```

### 2. Open the project folder
```bash
cd Sankranthi-Pongal-Sentiment-Analysis
```

### 3. Create and activate a virtual environment
```bash
python -m venv venv
```

Windows PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API key
Create a `.env` file in the project folder and add:
```env
GOOGLE_API_KEY=your_api_key_here
```

Never upload your `.env` file or API key to GitHub.

### 6. Run the analysis
```bash
python analyze_festival_sentiment.py
```

## Project Outputs
The program generates:
- `festival_sentiment_results.json`
- `festival_sentiment_results.csv`

## Important Note
The analysis is based on collected news article titles and available descriptions. Public sentiment is classified as insufficient evidence when the available news content does not support a reliable conclusion. The results represent collected news evidence and should not be treated as a representative public opinion survey or actual post-festival outcomes.

## Future Enhancements
- Expand regional news source coverage.
- Improve regional language analysis.
- Add more reliable state-level source verification.
- Improve sentiment analysis accuracy.

## Author
**Shivathmika Matla**
