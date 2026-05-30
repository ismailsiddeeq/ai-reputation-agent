"""
Google Reviews Fetcher — Pulls reviews from Google Business Profile.

Two modes:
1. SerpAPI (recommended for starting out — no Google verification needed)
2. Google Business Profile API (official, requires business verification)

Reviews are sent to Airtable via the review_processor module.
"""

import os
import json
import time
from datetime import datetime, timedelta

import requests
from dotenv import load_dotenv

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")
MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL", "")


def fetch_reviews_serpapi(place_id: str, business_name: str,
                          business_type: str = "local business") -> list[dict]:
    """
    Fetch Google reviews using SerpAPI.

    Get the place_id by searching for the business on Google Maps
    and copying the data-pid or CID from the URL.

    SerpAPI free tier: 100 searches/month.
    """
    if not SERPAPI_KEY:
        print("[WARN] No SERPAPI_KEY set. Using demo data.")
        return _demo_reviews(business_name, business_type)

    url = "https://serpapi.com/search.json"
    params = {
        "engine": "google_maps_reviews",
        "place_id": place_id,
        "api_key": SERPAPI_KEY,
        "sort_by": "newestFirst",
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    reviews = []
    for r in data.get("reviews", []):
        reviews.append({
            "reviewer_name": r.get("user", {}).get("name", "Anonymous"),
            "star_rating": r.get("rating", 5),
            "review_text": r.get("snippet", r.get("text", "")),
            "business_name": business_name,
            "business_type": business_type,
            "review_date": r.get("iso_date", datetime.now().isoformat()),
            "review_url": r.get("link", ""),
        })

    print(f"[OK] Fetched {len(reviews)} reviews for {business_name}")
    return reviews


def send_to_webhook(reviews: list[dict]) -> None:
    """Send reviews to Make.com webhook for processing."""
    if not MAKE_WEBHOOK_URL:
        print("[WARN] No MAKE_WEBHOOK_URL set. Skipping webhook.")
        return

    for review in reviews:
        response = requests.post(MAKE_WEBHOOK_URL, json=review, timeout=15)
        if response.ok:
            print(f"  → Sent review from {review['reviewer_name']} to Make.com")
        else:
            print(f"  → [ERR] Failed to send: {response.status_code}")
        time.sleep(1)  # Rate limiting


def fetch_and_forward(place_id: str, business_name: str,
                       business_type: str = "local business") -> list[dict]:
    """Fetch reviews and forward them to Make.com for processing."""
    reviews = fetch_reviews_serpapi(place_id, business_name, business_type)
    send_to_webhook(reviews)
    return reviews


def _demo_reviews(business_name: str, business_type: str) -> list[dict]:
    """Return demo reviews for testing without API keys."""
    return [
        {
            "reviewer_name": "Sarah M.",
            "star_rating": 5,
            "review_text": f"Best {business_type} in town! Friendly staff and great service. "
                           "Will definitely be recommending to friends and family.",
            "business_name": business_name,
            "business_type": business_type,
            "review_date": datetime.now().isoformat(),
        },
        {
            "reviewer_name": "James K.",
            "star_rating": 1,
            "review_text": "Terrible experience. Waited forever and the service was rude. "
                           "Will not be coming back. Charged me for things I didn't ask for.",
            "business_name": business_name,
            "business_type": business_type,
            "review_date": (datetime.now() - timedelta(days=1)).isoformat(),
        },
        {
            "reviewer_name": "Emily R.",
            "star_rating": 4,
            "review_text": "Really good overall. The only issue was parking — hard to find a spot. "
                           "But the service itself was top notch.",
            "business_name": business_name,
            "business_type": business_type,
            "review_date": (datetime.now() - timedelta(days=3)).isoformat(),
        },
    ]


if __name__ == "__main__":
    import sys

    if len(sys.argv) >= 3:
        place_id = sys.argv[1]
        business_name = sys.argv[2]
        business_type = sys.argv[3] if len(sys.argv) > 3 else "local business"
    else:
        print("Usage: python google_reviews_fetcher.py <place_id> <business_name> [business_type]")
        print("\nRunning demo mode...")
        place_id = "demo"
        business_name = "Demo Business"
        business_type = "restaurant"

    reviews = fetch_reviews_serpapi(place_id, business_name, business_type)
    for r in reviews:
        print(f"  {r['star_rating']}★ — {r['reviewer_name']}: {r['review_text'][:80]}...")
