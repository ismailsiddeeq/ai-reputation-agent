"""
Cold Outreach Emailer — Automates prospecting for new clients.

Generates personalized cold emails by analyzing a business's
existing Google reviews and showing them what AI-powered responses
could look like.
"""

import os
import json
from datetime import datetime

import openai
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ai_client = openai.OpenAI(api_key=OPENAI_API_KEY)


def generate_personalized_outreach(business_name: str, business_type: str,
                                     owner_name: str, city: str,
                                     sample_negative_review: str = "",
                                     avg_rating: float = 0,
                                     total_reviews: int = 0) -> dict:
    """
    Generate a personalized cold outreach email for a prospect.

    Returns a dict with subject, body, and follow_up versions.
    """

    # Generate a sample AI response to their actual bad review (the hook)
    sample_response = ""
    if sample_negative_review:
        response = ai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Write a professional, empathetic response to this negative Google review. 2-3 sentences max. Sound human, not corporate."},
                {"role": "user", "content": f"Business: {business_name} ({business_type})\nReview: {sample_negative_review}"}
            ],
            temperature=0.7,
            max_tokens=150
        )
        sample_response = response.choices[0].message.content.strip()

    # Generate the outreach email
    context = f"""Generate a cold outreach email for an AI reputation management service.

TARGET:
- Business: {business_name}
- Type: {business_type}
- Owner: {owner_name}
- City: {city}
- Current avg rating: {avg_rating}/5 ({total_reviews} reviews)
{f'- Sample negative review: "{sample_negative_review}"' if sample_negative_review else ''}
{f'- Sample AI response we generated: "{sample_response}"' if sample_response else ''}

RULES:
- Subject line: short, curiosity-driven, personalized. No spam triggers.
- Opening: reference something specific about their business (location, reviews, etc.)
- Hook: {"Show them the AI response we generated for their actual bad review." if sample_response else "Mention that unanswered reviews cost businesses 15-30% of potential customers."}
- Offer: Free 7-day trial — we'll respond to all their reviews for free for one week.
- CTA: "Want me to set it up? Takes 5 minutes. Just reply 'yes'."
- Length: under 150 words. Short paragraphs. Mobile-friendly.
- Tone: casual professional. Like a helpful neighbor, not a salesperson.
- NO: buzzwords, "leverage", "synergy", "game-changer", "revolutionary"

Return as JSON with keys: subject, body"""

    response = ai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You write cold emails that get replies. You sound like a real person, not a marketer."},
            {"role": "user", "content": context}
        ],
        temperature=0.8,
        max_tokens=400,
        response_format={"type": "json_object"}
    )

    email_data = json.loads(response.choices[0].message.content)

    # Generate follow-up email
    followup_prompt = f"""Write a short follow-up email (sent 3 days after no reply).

Original email subject: {email_data.get('subject', '')}
Business: {business_name}
Owner: {owner_name}

Rules:
- Under 50 words
- Reference the original email
- Add one new value point
- Keep same casual tone
- CTA: simple reply

Return as JSON with keys: subject, body"""

    followup_response = ai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You write follow-up emails that don't feel like follow-up emails."},
            {"role": "user", "content": followup_prompt}
        ],
        temperature=0.8,
        max_tokens=200,
        response_format={"type": "json_object"}
    )

    followup_data = json.loads(followup_response.choices[0].message.content)

    return {
        "initial": email_data,
        "follow_up": followup_data,
        "sample_response": sample_response,
        "generated_at": datetime.now().isoformat(),
    }


def generate_outreach_batch(prospects: list[dict]) -> list[dict]:
    """Generate personalized outreach for a batch of prospects."""
    results = []
    for i, prospect in enumerate(prospects, 1):
        print(f"Generating outreach {i}/{len(prospects)}: {prospect['business_name']}...")
        result = generate_personalized_outreach(**prospect)
        result["prospect"] = prospect
        results.append(result)
    return results


if __name__ == "__main__":
    # Demo: generate outreach for sample prospects
    prospects = [
        {
            "business_name": "Smile Bright Dental",
            "business_type": "dental practice",
            "owner_name": "Dr. Sarah",
            "city": "Austin, TX",
            "sample_negative_review": "Had to wait 40 minutes past my appointment. Staff seemed disorganized. The actual dental work was fine but the experience around it was frustrating.",
            "avg_rating": 3.8,
            "total_reviews": 47,
        },
        {
            "business_name": "Tony's Italian Kitchen",
            "business_type": "restaurant",
            "owner_name": "Tony",
            "city": "Denver, CO",
            "sample_negative_review": "Food was cold when it arrived. Server forgot our drinks twice. Used to love this place but quality has gone downhill.",
            "avg_rating": 4.1,
            "total_reviews": 234,
        },
        {
            "business_name": "CoolAir HVAC Services",
            "business_type": "HVAC company",
            "owner_name": "Mike",
            "city": "Phoenix, AZ",
            "sample_negative_review": "",
            "avg_rating": 4.5,
            "total_reviews": 89,
        },
    ]

    print("=" * 60)
    print("AI Reputation Agent — Outreach Email Generator")
    print("=" * 60)

    results = generate_outreach_batch(prospects)

    for result in results:
        prospect = result["prospect"]
        print(f"\n{'━' * 50}")
        print(f"PROSPECT: {prospect['business_name']} ({prospect['city']})")
        print(f"{'━' * 50}")

        print(f"\n📧 INITIAL EMAIL:")
        print(f"Subject: {result['initial']['subject']}")
        print(f"\n{result['initial']['body']}")

        if result.get("sample_response"):
            print(f"\n🤖 SAMPLE AI RESPONSE (used as hook):")
            print(f"{result['sample_response']}")

        print(f"\n📧 FOLLOW-UP EMAIL (Day 3):")
        print(f"Subject: {result['follow_up']['subject']}")
        print(f"\n{result['follow_up']['body']}")
