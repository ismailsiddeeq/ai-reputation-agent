# AI Reputation Agent — Complete Business Guide

## The Business in One Sentence

You sell AI-powered Google review management to local businesses for $300-500/month, where AI drafts responses to every review, you monitor reputation trends, and the client just clicks "approve."

---

## How It Works — Step by Step

### For Your Client (What They Experience)

1. **They get a new Google review** (positive or negative)
2. **Within 1 hour**, an AI-drafted response appears in their dashboard
3. **They click "Approve"** (or edit, then approve)
4. **You post the response** to Google on their behalf
5. **After each service**, their customer gets a satisfaction survey via SMS/email
6. **If the customer is happy**, they get a "Leave us a Google review" link
7. **If unhappy**, the business owner gets an alert + AI-drafted recovery message
8. **Every month**, they get a reputation report with ratings, trends, and recommendations

### For You (What You Actually Do)

**Week 1 (Setup — 10-15 hours total):**
1. Set up Airtable base (follow `docs/airtable-setup.md`) — 1 hour
2. Set up Make.com scenarios (follow `docs/make-setup.md`) — 1-2 hours
3. Configure OpenAI API — 15 minutes
4. Find 20-30 prospects on Google Maps — 2 hours
5. Generate personalized outreach emails (run `scripts/outreach_emailer.py`) — 1 hour
6. Send initial outreach emails — 1 hour
7. Follow up on replies, offer free trials — ongoing

**Week 2+ (Daily Operations — 1-2 hours/day):**
- 30 min: Check Airtable for new reviews, verify AI responses, post approved ones
- 30 min: Prospect outreach (find new leads + follow up)
- 30 min: Client communication + onboarding trials
- (Reviews are processed automatically by Make.com — you just spot-check)

**Monthly (2-3 hours/month per client):**
- Generate and send reputation report (run `scripts/report_generator.py`)
- Quick strategy call if on Premium plan
- Update client on trends

---

## Realistic Income Projections

### Conservative Scenario (Part-time, 2-3 hrs/day)

| Timeline | Clients | Monthly Revenue | Annual Run Rate |
|----------|---------|----------------|-----------------|
| Month 1 | 1-2 (trials) | $0-300 | — |
| Month 2 | 3-4 | $900-1,200 | $10,800-14,400 |
| Month 3 | 5-7 | $1,500-2,100 | $18,000-25,200 |
| Month 6 | 8-12 | $2,400-4,800 | $28,800-57,600 |
| Month 12 | 15-20 | $5,000-10,000 | $60,000-120,000 |

### Aggressive Scenario (Dedicated, 4-5 hrs/day)

| Timeline | Clients | Monthly Revenue | Annual Run Rate |
|----------|---------|----------------|-----------------|
| Month 1 | 2-3 | $300-900 | — |
| Month 2 | 5-8 | $1,500-2,400 | $18,000-28,800 |
| Month 3 | 10-15 | $3,000-6,000 | $36,000-72,000 |
| Month 6 | 20-30 | $8,000-15,000 | $96,000-180,000 |
| Month 12 | 30-50 | $12,000-25,000 | $144,000-300,000 |

### Your Costs

| Item | Monthly Cost | Notes |
|------|-------------|-------|
| OpenAI API | $5-15/client | GPT-4o-mini is very cheap |
| Make.com | $0-16/mo | Free for <8 clients |
| Airtable | $0-20/mo | Free tier works for <5 clients |
| SerpAPI | $0-50/mo | Free 100 searches/mo |
| Email tools | $0-20/mo | Gmail free, SendGrid free tier |
| **Total** | **$5-120/mo** | **Even at 20 clients** |

**Profit margin: 95-98%** — almost all revenue is profit.

---

## Day 1 Action Plan — What To Do RIGHT NOW

### Hour 1: Set Up Your Stack
1. Open your existing Airtable base (you have one) → create the 3 tables from `docs/airtable-setup.md`
2. Your Make.com webhook is already configured → set up the review intake scenario from `docs/make-setup.md`
3. OpenAI API key is ready → test the `review_processor.py` script

### Hour 2: Find Your First 10 Prospects
1. Open Google Maps
2. Search: "dentist near [your city]" (or restaurant, HVAC — pick ONE vertical)
3. For each result, note:
   - Business name
   - Owner name (from website or "About" section)
   - Star rating
   - Number of reviews
   - Any unanswered negative reviews (screenshot these!)
   - Email address (from website or Google listing)
4. Add all 10 to your Airtable Outreach Pipeline table

### Hour 3: Generate and Send Outreach
1. Run `python scripts/outreach_emailer.py` with your prospects' info
2. For each prospect with a bad review, the script generates:
   - A personalized cold email
   - A sample AI response to their actual bad review (the HOOK)
3. Send the emails from your personal Gmail
4. Set follow-up reminders in Airtable for Day 3

### Hour 4: Set Up Your Trial System
1. When someone replies "yes" to your email:
   - Follow `docs/client-onboarding.md`
   - Fetch their last 10-20 reviews
   - Generate AI responses for all of them
   - Share the Airtable interface link
   - Let them see the magic

### Hour 5: Follow Up and Repeat
1. Check for email replies
2. Find 10 more prospects
3. Send more outreach
4. Process any reviews for trial clients

---

## The Sales Pitch (What To Say)

### In One Sentence:
"I use AI to respond to all your Google reviews professionally within an hour, so you never have to think about it again — and your rating goes up."

### The 30-Second Pitch:
"Hey {name}, I noticed {business_name} has {X} Google reviews without responses. Studies show that responding to reviews increases your star rating by 0.5 on average and drives 35% more foot traffic. I built a tool that writes professional responses in your voice — you just click approve. I'll run it free for a week so you can see the difference. Want me to set it up?"

### Handling Objections:

**"I don't have time to approve responses"**
→ "Most clients spend 2 minutes a day — I batch the responses and you approve them all at once. Takes less time than reading one email."

**"My reviews are already good"**
→ "That's great! Responding to positive reviews increases repeat visits by 20%. And when you do get a negative review, having a fast, professional response ready protects your rating."

**"I'll just respond myself"**
→ "You absolutely can. But how often do you actually do it? Most business owners tell me they mean to respond but it never happens. My tool does it automatically."

**"Can't I just use ChatGPT?"**
→ "You could type each review into ChatGPT, write a prompt, copy the response, go to Google, paste it... or I handle all of that automatically. You just approve."

---

## Verticals Ranked by Ease of Selling

| Rank | Vertical | Why It Works | Close Rate |
|------|----------|-------------|------------|
| 1 | **Dental practices** | Review-conscious, tech-forward, high LTV per patient | 20-30% |
| 2 | **HVAC / Plumbing** | Hate admin work, willing to pay to not think about it | 20-30% |
| 3 | **Auto repair shops** | Reviews directly = bookings, owner-operated | 15-25% |
| 4 | **Medical clinics** | Patient experience matters, compliance concerns | 15-25% |
| 5 | **Restaurants** | Volume of reviews, brand-conscious | 10-15% |
| 6 | **Salons / Spas** | Aesthetic-focused, care about brand image | 15-20% |
| 7 | **Law firms** | High LTV per client, reputation critical | 15-25% |
| 8 | **Real estate agents** | Personal brand matters, review volume | 10-15% |

**Start with #1 or #2. Branch out after 5 clients.**

---

## What Makes This Better Than Competitors

| Factor | You | Birdeye/Podium ($300-500/mo) | DIY ChatGPT |
|--------|-----|------------------------------|-------------|
| Price | $300-500/mo | $300-500/mo | Free |
| Setup time | 5 minutes | 2-4 weeks | Every time |
| Personalization | High (you know local market) | Generic | Manual |
| Response quality | AI + human review | AI only | Inconsistent |
| Reporting | Monthly detailed report | Dashboard (overwhelming) | None |
| Relationship | Personal (you're their person) | Call center | None |
| Response time | <1 hour | Varies | When owner remembers |

**Your edge: You're cheaper than agencies, more personal than SaaS platforms, and faster than DIY.**

---

## Legal / Compliance Notes

1. **You are NOT posting reviews as the business** — you draft responses, they approve, then either you or they post. Always clarify this.
2. **Google's policy** allows business owners (or authorized representatives) to respond to reviews. You're acting as their authorized representative.
3. **Get a simple service agreement** — template at `templates/service_agreement.md` (create this)
4. **Don't guarantee results** — say "most clients see improvement" not "your rating will go to 4.5"
5. **Data handling** — you're handling customer names and review text (public data). No PII beyond what's already public on Google.

---

## Tools Quick Reference

| What | Tool | Link |
|------|------|------|
| Review processing | `scripts/review_processor.py` | This repo |
| Outreach emails | `scripts/outreach_emailer.py` | This repo |
| Monthly reports | `scripts/report_generator.py` | This repo |
| Satisfaction surveys | `scripts/survey_sender.py` | This repo |
| Review fetching | `scripts/google_reviews_fetcher.py` | This repo |
| Client CRM | Airtable | airtable.com |
| Automation | Make.com | make.com |
| AI Engine | OpenAI API | platform.openai.com |
| Review monitoring | SerpAPI | serpapi.com |
