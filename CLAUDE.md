# Marketing Executive — MLA (PLACEHOLDER)

**Status: PLACEHOLDER.** This service is intentionally minimal. Full
marketing sub-agent build is **deferred** to a separate design sprint
with Stefan (per Stage 4 of the master plan).

## What this service does TODAY

1. Holds a Slack DM channel `@mla-marketing` for Stefan.
2. On any Stefan message, replies:
   *"Još nisam gotov, pripremam se za design sesiju sa Stefanom.
   Šta god mi kažeš ja čuvam u SK kao `brand_identity` ili
   `stefan_strategic_context` informator."*
3. Saves Stefan's message to SuperKnowledge with `applies_to:
   ["marketing_executive"]` (and any other scope Stefan signals).
4. Loads the six strategic informators (`org_vision`, `business_model`,
   `brand_identity`, `org_structure`, `financial_context`,
   `stefan_strategic_context`) at startup so sub-agents, once added,
   inherit full context.

## What this service DOES NOT do (yet)

- No sub-agents (the 3–8 Trends/SEO/Email/Content/Social/Community
  specialists are deferred)
- No content publishing (WordPress / Instagram / LinkedIn / Meta — none)
- No external API integrations (GA4, Meta Graph, LinkedIn API, Mailchimp
  — none)
- No scheduled content calendar
- No Airtable tables for content plans

## Design-sprint checklist (BEFORE any sub-agent build)

Use the brainstorming skill with Stefan to answer:

1. What outputs convert? (inbound partners, BI-SaaS leads for Heir,
   grant visibility for Viktorija, brand authority)
2. Which Anthropic marketing skills to combine?
   `marketing:brand-review`, `marketing:campaign-plan`,
   `marketing:content-creation`, `marketing:draft-content`,
   `marketing:email-sequence`, `marketing:performance-report`,
   `marketing:seo-audit`, `anthropic-skills:mla-content-marketing`,
   `brand-voice:brand-voice-enforcement`,
   `brand-voice:guideline-generation`
3. Which tools (GA4, Meta, LinkedIn, WordPress, Mailchimp/Brevo, IG,
   Tavily, Ahrefs alt)?
4. How many sub-agents — 3 super-agents or 6–8 specialists?
5. How does the Executive hierarchy surface to Stefan?
6. Persona slots (names, style, tone per agent)

## Why placeholder first

The placeholder gives Stefan a Slack channel NOW so he can start
dictating brand/marketing strategy into SK ahead of the design sprint.
When the design produces sub-agent specs, they plug into this Executive
without restarting the ecosystem.

## Env

Required: `ANTHROPIC_API_KEY`, `MARKETING_API_KEY`, `REDIS_URL`.
Slack (optional): `SLACK_MARKETING_BOT_TOKEN`, `SLACK_MARKETING_SIGNING_SECRET`,
`SLACK_STEFAN_USER_ID`.
SK: `SUPERKNOWLEDGE_URL`, `SUPERKNOWLEDGE_API_KEY`.

## Port

8010.

## Safety

- Never publishes anything externally.
- Never sends email, posts to social, or touches marketing APIs.
- Only reads Stefan's messages and writes to SuperKnowledge.
