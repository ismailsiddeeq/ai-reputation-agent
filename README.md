# AI Reputation Agent for Local Businesses

An end-to-end AI-powered reputation management system that monitors Google reviews, generates professional AI responses, sends follow-up surveys, and produces monthly reputation reports — all automated via Make.com + Airtable + OpenAI.

## What This Is

A **done-for-you business** you can sell to local businesses (dentists, restaurants, HVAC, plumbers, salons, etc.) for $300-500/month per client. The system:

1. **Monitors** new Google reviews via webhook/scraper
2. **Generates** professional, on-brand AI responses (handles both positive and negative reviews)
3. **Sends** post-service satisfaction surveys to catch issues before they become bad reviews
4. **Produces** monthly reputation reports with trends, sentiment analysis, and recommendations
5. **Manages** your client pipeline and outreach in Airtable

## Architecture

```
Google Reviews (webhook/scraper)
        │
        ▼
   Make.com Webhook ──► Airtable (store review)
        │
        ▼
   OpenAI API (generate response)
        │
        ▼
   Airtable (store draft response)
        │
        ▼
   Client Dashboard (Airtable Interface)
        │
        ▼
   Monthly Report Generator (Python script)
```

## Tech Stack

| Component | Tool | Cost |
|-----------|------|------|
| Automation | Make.com | Free tier (1,000 ops/mo) → $9/mo |
| Database/CRM | Airtable | Free tier → $20/mo |
| AI Engine | OpenAI GPT-4o-mini | ~$5-15/mo per client |
| Review Monitoring | Google Business Profile API / SerpAPI | Free-$50/mo |
| Email Outreach | Gmail/SendGrid | Free |
| Hosting (scripts) | GitHub Actions / local cron | Free |

**Total cost per client: ~$5-15/mo | You charge: $300-500/mo | Margin: 95%+**

## Quick Start

```bash
# 1. Clone this repo
git clone https://github.com/ismailsiddeeq/ai-local-business-modernizer.git

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment template
cp .env.example .env
# Fill in your API keys

# 4. Set up Airtable base (see docs/airtable-setup.md)

# 5. Set up Make.com workflows (see docs/make-setup.md)

# 6. Run the review processor
python scripts/review_processor.py

# 7. Generate a report
python scripts/report_generator.py --client "Example Dental"
```

## Project Structure

```
ai-reputation-agent/
├── README.md                          # You're here
├── BUSINESS_GUIDE.md                  # Full step-by-step business guide
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment variable template
├── scripts/
│   ├── review_processor.py            # Core: process reviews + generate AI responses
│   ├── report_generator.py            # Monthly reputation report generator
│   ├── outreach_emailer.py            # Cold outreach email sender
│   ├── survey_sender.py               # Post-service satisfaction survey sender
│   └── google_reviews_fetcher.py      # Fetch reviews from Google
├── templates/
│   ├── outreach_emails/               # Cold email templates for prospecting
│   │   ├── initial_outreach.md
│   │   ├── follow_up_1.md
│   │   ├── follow_up_2.md
│   │   └── breakup_email.md
│   ├── review_responses/              # AI prompt templates for review responses
│   │   ├── positive_review.md
│   │   ├── negative_review.md
│   │   └── neutral_review.md
│   ├── survey_template.md             # Satisfaction survey template
│   └── report_template.md             # Monthly report template
├── make_blueprints/
│   ├── review_webhook.json            # Make.com blueprint: review intake
│   ├── response_generator.json        # Make.com blueprint: AI response
│   └── survey_automation.json         # Make.com blueprint: survey sender
├── docs/
│   ├── airtable-setup.md              # Airtable base setup guide
│   ├── make-setup.md                  # Make.com workflow setup guide
│   ├── client-onboarding.md           # How to onboard a new client
│   ├── pricing-guide.md               # Pricing strategy and packages
│   └── scaling-playbook.md            # How to scale from 1 to 50 clients
└── .github/
    └── workflows/
        └── daily_review_check.yml     # GitHub Actions: daily review fetch
```

## License

MIT
