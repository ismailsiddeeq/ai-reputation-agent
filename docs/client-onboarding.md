# Client Onboarding Checklist

## When a new client signs up, follow this process:

### Phase 1: Setup (15-30 minutes)

- [ ] **Get business info**
  - Business name (exactly as on Google)
  - Business type (dental, restaurant, HVAC, etc.)
  - Owner's name and email
  - Phone number for review responses
  - Google Business Profile link
  - Google Place ID (from Google Maps URL)
  - Google review link (for survey "leave us a review" redirect)

- [ ] **Add to Airtable**
  - Create record in Clients table
  - Set Plan and Monthly Fee
  - Set Status to "Trial" or "Active"

- [ ] **Configure review monitoring**
  - Add their Google Place ID to the daily review fetch script
  - Or set up SerpAPI monitoring for their business
  - Test webhook with a sample review

- [ ] **Customize AI voice**
  - Ask client: "How do you want to sound in responses? Casual? Professional? Warm?"
  - Get their owner name/title for sign-offs
  - Note any specific phrases they use or avoid
  - Create a custom system prompt note in their Airtable record

### Phase 2: First Week (Trial period)

- [ ] **Process existing reviews**
  - Fetch their last 10-20 reviews
  - Generate AI responses for all of them
  - Send to client for approval via Airtable interface link
  - Post approved responses to Google (manually or via API)

- [ ] **Show value immediately**
  - Send client a summary: "We responded to X reviews in Y hours"
  - Highlight the negative review responses specifically
  - Share their current reputation metrics

### Phase 3: Handoff to Automation

- [ ] **Activate automated monitoring**
  - Turn on daily review fetch for their Place ID
  - Set up webhook → AI response → Airtable pipeline
  - Configure notification email when new reviews come in

- [ ] **Set up survey system** (if included in plan)
  - Get customer contact list or POS integration
  - Configure post-service survey timing
  - Set up review request redirect for happy customers

- [ ] **Schedule first monthly report**
  - Set calendar reminder for end of first month
  - Generate and send first reputation report

### Phase 4: Billing

- [ ] **Set up recurring payment**
  - Send invoice via Stripe/PayPal/Square
  - Set up auto-billing for monthly retainer
  - Document payment terms in Airtable

---

## Onboarding Email Template

Subject: You're all set up! Here's what happens next

Hi {owner_name},

Welcome aboard! I've set up your AI reputation management system. Here's what you can expect:

**This week (trial):**
- I've already generated AI responses for your last {X} Google reviews
- You can review and approve them here: {airtable_interface_link}
- I'll also respond to any new reviews that come in this week

**Going forward:**
- Every new Google review → AI-drafted response in your dashboard within 1 hour
- You approve with one click → I post it to Google
- Monthly reputation report delivered on the 1st
- Satisfaction surveys sent to customers after service (catching issues before they become bad reviews)

**Your dashboard:** {airtable_interface_link}

If you have any questions, just reply to this email. I'm here to make your online reputation effortless.

Best,
{your_name}
