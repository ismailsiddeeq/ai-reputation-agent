"""
Review Processor — Core engine of the AI Reputation Agent.

Takes incoming Google reviews (via webhook, API, or manual entry),
generates professional AI responses using OpenAI, and stores everything
in Airtable for client review and approval.
"""

import os
import json
import sys
from datetime import datetime

import openai
import requests
from pyairtable import Api
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")

REVIEWS_TABLE = "Reviews"
CLIENTS_TABLE = "Clients"

client = openai.OpenAI(api_key=OPENAI_API_KEY)
airtable = Api(AIRTABLE_API_KEY)


def get_review_response_prompt(review_text: str, star_rating: int, business_name: str,
                                business_type: str, reviewer_name: str) -> str:
    """Build the prompt for generating a review response."""

    if star_rating >= 4:
        tone = "warm, grateful, and genuinely appreciative"
        goal = "Thank them specifically for what they mentioned, reinforce the positive experience, and subtly encourage them to return or refer friends."
    elif star_rating == 3:
        tone = "professional, empathetic, and solution-oriented"
        goal = "Acknowledge their mixed experience, ask what could be improved, and invite them to reach out directly so you can make it right."
    else:
        tone = "deeply empathetic, professional, and recovery-focused"
        goal = "Sincerely apologize for their poor experience, acknowledge the specific issues they raised without being defensive, offer a concrete next step to resolve the situation, and provide direct contact info."

    return f"""You are a reputation management specialist for {business_name}, a {business_type}.

Write a Google review response to the following review.

REVIEW:
- Reviewer: {reviewer_name}
- Rating: {star_rating}/5 stars
- Review text: "{review_text}"

RESPONSE GUIDELINES:
- Tone: {tone}
- Goal: {goal}
- Length: 2-4 sentences. Never more than 100 words.
- Address the reviewer by first name.
- Reference specific details from their review to show you actually read it.
- NEVER use generic phrases like "We appreciate your feedback" or "Your satisfaction is our priority."
- NEVER be defensive or make excuses.
- If negative: offer a specific way to reach you (e.g., "Please call us at..." or "Email me directly at...").
- Sign off with the owner's first name or "The {business_name} Team."
- Sound like a real human, not a corporate bot.

Write ONLY the response text. No subject line, no quotes, no formatting."""


def generate_response(review_text: str, star_rating: int, business_name: str,
                       business_type: str, reviewer_name: str) -> str:
    """Generate an AI response to a Google review."""
    prompt = get_review_response_prompt(
        review_text, star_rating, business_name, business_type, reviewer_name
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You write authentic, human-sounding Google review responses for local businesses. You never sound like AI."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=200
    )
    return response.choices[0].message.content.strip()


def classify_sentiment(review_text: str, star_rating: int) -> str:
    """Classify review sentiment."""
    if star_rating >= 4:
        return "Positive"
    elif star_rating == 3:
        return "Neutral"
    else:
        return "Negative"


def extract_themes(review_text: str) -> list[str]:
    """Extract key themes from a review using AI."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Extract 1-3 key themes from this review. Return as comma-separated values. Examples: service speed, staff friendliness, cleanliness, pricing, wait time, product quality."},
            {"role": "user", "content": review_text}
        ],
        temperature=0.3,
        max_tokens=50
    )
    themes_str = response.choices[0].message.content.strip()
    return [t.strip() for t in themes_str.split(",")]


def process_review(review_data: dict) -> dict:
    """
    Process a single review end-to-end.

    review_data should contain:
    - reviewer_name: str
    - star_rating: int (1-5)
    - review_text: str
    - business_name: str
    - business_type: str
    - review_date: str (ISO format)
    - review_url: str (optional)
    """
    reviewer_name = review_data.get("reviewer_name", "Valued Customer")
    star_rating = review_data.get("star_rating", 5)
    review_text = review_data.get("review_text", "")
    business_name = review_data.get("business_name", "")
    business_type = review_data.get("business_type", "local business")
    review_date = review_data.get("review_date", datetime.now().isoformat())
    review_url = review_data.get("review_url", "")

    # Generate AI response
    ai_response = generate_response(
        review_text, star_rating, business_name, business_type, reviewer_name
    )

    # Classify sentiment
    sentiment = classify_sentiment(review_text, star_rating)

    # Extract themes
    themes = extract_themes(review_text)

    # Build record for Airtable
    record = {
        "Reviewer Name": reviewer_name,
        "Star Rating": star_rating,
        "Review Text": review_text,
        "AI Response": ai_response,
        "Sentiment": sentiment,
        "Themes": ", ".join(themes),
        "Business Name": business_name,
        "Review Date": review_date,
        "Review URL": review_url,
        "Status": "Pending Approval",
        "Processed At": datetime.now().isoformat(),
    }

    return record


def save_to_airtable(record: dict) -> str:
    """Save a processed review record to Airtable."""
    table = airtable.table(AIRTABLE_BASE_ID, REVIEWS_TABLE)
    result = table.create(record)
    return result["id"]


def process_and_save(review_data: dict) -> dict:
    """Process a review and save it to Airtable. Returns the full record."""
    record = process_review(review_data)
    record_id = save_to_airtable(record)
    record["airtable_id"] = record_id
    print(f"[OK] Processed review from {record['Reviewer Name']} "
          f"({record['Star Rating']}★) → {record['Sentiment']}")
    return record


def process_batch(reviews: list[dict]) -> list[dict]:
    """Process a batch of reviews."""
    results = []
    for i, review in enumerate(reviews, 1):
        print(f"\nProcessing review {i}/{len(reviews)}...")
        result = process_and_save(review)
        results.append(result)
    return results


# --- Webhook handler (for Make.com integration) ---

def handle_webhook_payload(payload: dict) -> dict:
    """
    Handle incoming webhook from Make.com.
    Expected payload format from Make.com Google Reviews module.
    """
    review_data = {
        "reviewer_name": payload.get("author_name", payload.get("reviewer_name", "Customer")),
        "star_rating": int(payload.get("rating", payload.get("star_rating", 5))),
        "review_text": payload.get("text", payload.get("review_text", "")),
        "business_name": payload.get("business_name", ""),
        "business_type": payload.get("business_type", "local business"),
        "review_date": payload.get("time", payload.get("review_date", datetime.now().isoformat())),
        "review_url": payload.get("review_url", ""),
    }
    return process_and_save(review_data)


if __name__ == "__main__":
    # Demo: process a sample review
    sample_reviews = [
        {
            "reviewer_name": "Sarah M.",
            "star_rating": 5,
            "review_text": "Dr. Johnson and his team were amazing! The dental cleaning was thorough and painless. The office is spotless and the receptionist was so friendly. Will definitely be coming back!",
            "business_name": "Johnson Family Dental",
            "business_type": "dental practice",
            "review_date": "2026-05-30",
        },
        {
            "reviewer_name": "Mike T.",
            "star_rating": 2,
            "review_text": "Waited over 45 minutes past my appointment time. When I finally saw the dentist, the visit felt rushed. The billing was also confusing - I was charged for services I didn't agree to.",
            "business_name": "Johnson Family Dental",
            "business_type": "dental practice",
            "review_date": "2026-05-29",
        },
        {
            "reviewer_name": "Lisa R.",
            "star_rating": 3,
            "review_text": "The cleaning was fine but the office felt a bit dated. Staff was nice enough but seemed overwhelmed. Average experience overall.",
            "business_name": "Johnson Family Dental",
            "business_type": "dental practice",
            "review_date": "2026-05-28",
        },
    ]

    print("=" * 60)
    print("AI Reputation Agent — Review Processor Demo")
    print("=" * 60)

    for review in sample_reviews:
        record = process_review(review)
        print(f"\n{'─' * 40}")
        print(f"Reviewer: {record['Reviewer Name']} | {record['Star Rating']}★ | {record['Sentiment']}")
        print(f"Themes: {record['Themes']}")
        print(f"Review: {record['Review Text'][:100]}...")
        print(f"\nAI Response:\n{record['AI Response']}")
