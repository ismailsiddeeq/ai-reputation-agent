"""
Post-Service Satisfaction Survey Sender.

Sends automated satisfaction surveys to customers after service,
catching issues BEFORE they become negative reviews.
"""

import os
import json
from datetime import datetime

import openai
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ai_client = openai.OpenAI(api_key=OPENAI_API_KEY)


def generate_survey_message(customer_name: str, business_name: str,
                             business_type: str, service_type: str = "") -> dict:
    """
    Generate a personalized post-service survey message.

    Returns dict with: sms_message, email_subject, email_body
    """
    prompt = f"""Generate a post-service satisfaction check-in for a {business_type}.

Customer: {customer_name}
Business: {business_name}
Service: {service_type if service_type else 'general service'}

Create THREE versions:

1. SMS (under 160 chars): casual, friendly, asks how it went, includes a simple rating mechanism (reply 1-5)
2. Email subject: short, personal, not spammy
3. Email body: 3-4 sentences, warm tone, asks for feedback, if happy → ask for Google review with link placeholder [REVIEW_LINK], if not → offer to make it right

Return as JSON with keys: sms, email_subject, email_body"""

    response = ai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You write customer communication that sounds genuinely caring, not automated."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=400,
        response_format={"type": "json_object"}
    )

    result = json.loads(response.choices[0].message.content)
    result["generated_at"] = datetime.now().isoformat()
    result["customer_name"] = customer_name
    result["business_name"] = business_name
    return result


def generate_followup_for_unhappy(customer_name: str, business_name: str,
                                    complaint: str) -> str:
    """Generate a recovery message for an unhappy customer."""
    prompt = f"""A customer rated their experience poorly and shared this feedback:
"{complaint}"

Write a brief, empathetic recovery message from {business_name}.
- Apologize sincerely (1 sentence)
- Acknowledge the specific issue (1 sentence)
- Offer a concrete resolution — discount, redo, or personal call from owner (1 sentence)
- Under 75 words total
- Address them as {customer_name}"""

    response = ai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You write service recovery messages that turn unhappy customers into loyal ones."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.6,
        max_tokens=150
    )
    return response.choices[0].message.content.strip()


if __name__ == "__main__":
    print("=" * 60)
    print("AI Reputation Agent — Survey Generator Demo")
    print("=" * 60)

    # Generate survey messages
    survey = generate_survey_message(
        customer_name="Sarah",
        business_name="Johnson Family Dental",
        business_type="dental practice",
        service_type="teeth cleaning"
    )

    print(f"\n📱 SMS Message:")
    print(f"  {survey['sms']}")
    print(f"\n📧 Email:")
    print(f"  Subject: {survey['email_subject']}")
    print(f"  Body: {survey['email_body']}")

    # Generate recovery message
    print(f"\n{'─' * 40}")
    print("Recovery message for unhappy customer:")
    recovery = generate_followup_for_unhappy(
        customer_name="Mike",
        business_name="Johnson Family Dental",
        complaint="I waited 45 minutes and the billing was wrong."
    )
    print(f"\n{recovery}")
