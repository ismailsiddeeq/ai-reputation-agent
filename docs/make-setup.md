# Make.com Workflow Setup Guide

## Overview

You'll create 2 main scenarios in Make.com:

1. **Review Intake** — Receives new reviews → generates AI response → stores in Airtable
2. **Survey Automation** — Sends post-service surveys → routes responses

---

## Scenario 1: Review Intake

### Step 1: Create Webhook Trigger
1. Create new scenario → Add module → **Webhooks** → **Custom webhook**
2. Name it: `new-review-intake`
3. Copy the webhook URL → save as `MAKE_WEBHOOK_URL` in your `.env`
4. Click **Run once** → send a test payload:

```json
{
  "reviewer_name": "Test User",
  "star_rating": 5,
  "review_text": "Great service!",
  "business_name": "Test Business",
  "business_type": "restaurant",
  "review_date": "2026-05-30",
  "review_url": ""
}
```

### Step 2: Add OpenAI Module (Generate Response)
1. Add module → **OpenAI** → **Create a Chat Completion**
2. Connect your OpenAI account (paste API key)
3. Settings:
   - Model: `gpt-4o-mini`
   - System message: `You write authentic, human-sounding Google review responses for local businesses. You never sound like AI.`
   - User message: (use the prompt from `make_blueprints/review_webhook.json`)
   - Temperature: 0.7
   - Max tokens: 200

### Step 3: Add OpenAI Module (Extract Themes)
1. Add another **OpenAI** → **Create a Chat Completion**
2. System message: `Extract 1-3 key themes. Return comma-separated.`
3. User message: `{{1.review_text}}`
4. Temperature: 0.3, Max tokens: 50

### Step 4: Add Airtable Module (Store Review)
1. Add module → **Airtable** → **Create a Record**
2. Connect Airtable (paste API key)
3. Select your base and "Reviews" table
4. Map fields:
   - Reviewer Name → `{{1.reviewer_name}}`
   - Star Rating → `{{1.star_rating}}`
   - Review Text → `{{1.review_text}}`
   - AI Response → `{{2.choices[].message.content}}`
   - Sentiment → Use IF formula: `{{if(1.star_rating >= 4, "Positive", if(1.star_rating == 3, "Neutral", "Negative"))}}`
   - Themes → `{{3.choices[].message.content}}`
   - Business Name → `{{1.business_name}}`
   - Review Date → `{{1.review_date}}`
   - Status → `Pending Approval`

### Step 5: Save and Activate
1. Click the clock icon → Set scheduling to **Immediately**
2. Turn on the scenario
3. Test by sending another webhook payload

---

## Scenario 2: Daily Review Check

For automated review fetching (runs daily):

### Step 1: Schedule Trigger
1. Create new scenario → **Schedule** trigger
2. Set to run every day at 8:00 AM

### Step 2: HTTP Module (Fetch Reviews)
1. Add **HTTP** → **Make a request**
2. URL: `https://serpapi.com/search.json`
3. Method: GET
4. Query parameters:
   - engine: `google_maps_reviews`
   - place_id: (from Airtable Clients table)
   - api_key: (your SerpAPI key)
   - sort_by: `newestFirst`

### Step 3: Iterator + Filter
1. Add **Iterator** on the reviews array
2. Add **Filter**: only process reviews from the last 24 hours

### Step 4: Webhook Call
1. Add **HTTP** → **Make a request**
2. POST to your review intake webhook URL
3. Body: the review data

---

## Cost Breakdown

| Plan | Operations/month | Cost | Good for |
|------|-----------------|------|----------|
| Free | 1,000 | $0 | 1-3 clients |
| Core | 10,000 | $9/mo | 4-10 clients |
| Pro | 10,000 | $16/mo | 10-20 clients (priority) |

At ~30 reviews/client/month × 4 operations per review = ~120 ops/client.
Free tier handles ~8 clients. Core handles ~80 clients.
