"""
Monthly Reputation Report Generator.

Pulls review data from Airtable, analyzes trends, and generates
a professional PDF/HTML report to send to clients.
"""

import os
import json
from datetime import datetime, timedelta
from collections import Counter

import openai
from pyairtable import Api
from pyairtable.formulas import match
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")

REVIEWS_TABLE = "Reviews"

ai_client = openai.OpenAI(api_key=OPENAI_API_KEY)
airtable = Api(AIRTABLE_API_KEY)


def fetch_client_reviews(business_name: str, days: int = 30) -> list[dict]:
    """Fetch reviews for a client from Airtable within a date range."""
    table = airtable.table(AIRTABLE_BASE_ID, REVIEWS_TABLE)
    all_records = table.all(formula=match({"Business Name": business_name}))

    cutoff = datetime.now() - timedelta(days=days)
    reviews = []
    for record in all_records:
        fields = record.get("fields", {})
        review_date_str = fields.get("Review Date", "")
        if review_date_str:
            try:
                review_date = datetime.fromisoformat(review_date_str.replace("Z", "+00:00"))
                if review_date.replace(tzinfo=None) >= cutoff:
                    reviews.append(fields)
            except ValueError:
                reviews.append(fields)
        else:
            reviews.append(fields)

    return reviews


def calculate_metrics(reviews: list[dict]) -> dict:
    """Calculate key reputation metrics."""
    if not reviews:
        return {
            "total_reviews": 0,
            "avg_rating": 0,
            "sentiment_breakdown": {},
            "top_themes": [],
            "rating_distribution": {},
            "response_rate": 0,
        }

    ratings = [r.get("Star Rating", 0) for r in reviews]
    sentiments = [r.get("Sentiment", "Unknown") for r in reviews]
    themes_raw = [r.get("Themes", "") for r in reviews]

    all_themes = []
    for t in themes_raw:
        if t:
            all_themes.extend([x.strip() for x in t.split(",")])

    statuses = [r.get("Status", "") for r in reviews]
    responded = sum(1 for s in statuses if s in ("Approved", "Posted"))

    return {
        "total_reviews": len(reviews),
        "avg_rating": round(sum(ratings) / len(ratings), 2) if ratings else 0,
        "sentiment_breakdown": dict(Counter(sentiments)),
        "top_themes": [t for t, _ in Counter(all_themes).most_common(5)],
        "rating_distribution": dict(Counter(ratings)),
        "response_rate": round(responded / len(reviews) * 100, 1) if reviews else 0,
    }


def generate_executive_summary(metrics: dict, business_name: str) -> str:
    """Generate an AI-written executive summary for the report."""
    prompt = f"""Write a brief executive summary (3-4 sentences) for a monthly reputation report.

Business: {business_name}
Period: Last 30 days
Total reviews: {metrics['total_reviews']}
Average rating: {metrics['avg_rating']}/5
Sentiment breakdown: {json.dumps(metrics['sentiment_breakdown'])}
Top themes mentioned: {', '.join(metrics['top_themes'])}
Response rate: {metrics['response_rate']}%

Write in a professional but friendly tone. Highlight what's going well and what needs attention.
If the average rating is above 4.0, lead with the positive. If below 3.5, lead with the concern.
Be specific and actionable."""

    response = ai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You write concise, actionable business reports."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.5,
        max_tokens=200
    )
    return response.choices[0].message.content.strip()


def generate_recommendations(metrics: dict, reviews: list[dict]) -> str:
    """Generate AI-powered recommendations based on review analysis."""
    negative_reviews = [r for r in reviews if r.get("Sentiment") == "Negative"]
    negative_excerpts = [r.get("Review Text", "")[:150] for r in negative_reviews[:5]]

    prompt = f"""Based on this review data, provide 3 specific, actionable recommendations.

Average rating: {metrics['avg_rating']}/5
Top themes: {', '.join(metrics['top_themes'])}
Negative review excerpts: {json.dumps(negative_excerpts)}
Response rate: {metrics['response_rate']}%

Format as a numbered list. Each recommendation should be:
- Specific (not "improve service" but "reduce wait times by implementing a text notification system")
- Actionable (something they can do this week)
- Tied to the data (reference the themes or specific complaints)"""

    response = ai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a reputation management consultant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.5,
        max_tokens=300
    )
    return response.choices[0].message.content.strip()


def generate_report(business_name: str, days: int = 30) -> str:
    """Generate a complete monthly reputation report."""
    reviews = fetch_client_reviews(business_name, days)
    metrics = calculate_metrics(reviews)
    summary = generate_executive_summary(metrics, business_name)
    recommendations = generate_recommendations(metrics, reviews)

    report_date = datetime.now().strftime("%B %Y")

    # Rating distribution bar chart (text-based)
    rating_bars = ""
    for stars in range(5, 0, -1):
        count = metrics["rating_distribution"].get(stars, 0)
        pct = round(count / metrics["total_reviews"] * 100) if metrics["total_reviews"] else 0
        bar = "█" * (pct // 2)
        rating_bars += f"  {stars}★  {'█' * max(1, pct // 2):<50} {count} ({pct}%)\n"

    report = f"""
{'=' * 60}
  MONTHLY REPUTATION REPORT
  {business_name}
  {report_date}
{'=' * 60}

EXECUTIVE SUMMARY
{'─' * 40}
{summary}

KEY METRICS
{'─' * 40}
  Total Reviews:     {metrics['total_reviews']}
  Average Rating:    {'⭐' * round(metrics['avg_rating'])} {metrics['avg_rating']}/5.0
  Response Rate:     {metrics['response_rate']}%

RATING DISTRIBUTION
{'─' * 40}
{rating_bars}

SENTIMENT BREAKDOWN
{'─' * 40}
  Positive:  {metrics['sentiment_breakdown'].get('Positive', 0)}
  Neutral:   {metrics['sentiment_breakdown'].get('Neutral', 0)}
  Negative:  {metrics['sentiment_breakdown'].get('Negative', 0)}

TOP THEMES MENTIONED
{'─' * 40}
{chr(10).join(f'  • {t}' for t in metrics['top_themes'])}

RECOMMENDATIONS
{'─' * 40}
{recommendations}

{'=' * 60}
  Report generated by AI Reputation Agent
  {datetime.now().strftime('%Y-%m-%d %H:%M')}
{'=' * 60}
"""
    return report


if __name__ == "__main__":
    import sys

    business_name = sys.argv[1] if len(sys.argv) > 1 else "Johnson Family Dental"
    days = int(sys.argv[2]) if len(sys.argv) > 2 else 30

    print(f"Generating report for {business_name} (last {days} days)...")
    report = generate_report(business_name, days)
    print(report)

    # Save to file
    filename = f"report_{business_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m')}.txt"
    with open(filename, "w") as f:
        f.write(report)
    print(f"\nReport saved to: {filename}")
