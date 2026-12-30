# 11 · UC5 Content and SEO generation

[Flows index](../README.md) · [Digital page](../../docs/11-digital-and-e-commerce.md#uc5-content-and-seo-generation) · [Interactive explorer](../index.html#11-uc5)

> Draft destination and route pages in many languages with GenAI, checked by people for brand voice and for travel advice such as visa rules before anything is published.

![End-to-end swimlane for Content and SEO generation](../svg/11-uc5.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A new route launch, a season change, or the monthly content plan picking pages with the most search demand. |
| Who owns the decision | Head of digital content |
| Who else acts | Content editor: reviews and approves every page<br>SEO specialist: picks topics and keywords<br>Native-language reviewer: checks each translation<br>Legal counsel: reviews visa and entry advice wording |
| Systems touched | Content management system, LLM gateway, Web analytics, Translation memory |
| Technique | Search-demand forecast to choose pages, then GenAI drafting with retrieval from approved sources, brand guardrails and human review. |
| Maturity, wave, risk | Proven, Wave 1, Tier 3: customer-facing |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Content plan**<br>Every month | Organic visits per page in next 90 days | Search trend per destination<br>Language of the market<br>Pages missing or out of date<br>Route launch dates | Traffic the new page will get<br>Competitor pages next month |
| 2 | **Draft written**<br>Per page brief | Draft page in brand voice, facts cited to sources | Approved facts for the destination<br>Brand tone rules<br>Keywords for the page<br>Flights and frequency | Reader reaction<br>Rule changes after drafting |
| 3 | **Fact and advice check**<br>Before publish | Claims needing human check (visa, health, safety) | Claims about visas and entry rules<br>Images and quotes used<br>Date the source was checked | Future rule changes |
| 4 | **Translate and publish**<br>After approval | Translated page matching approved source | Approved wording in source language<br>Brand glossary terms | Search ranking after publish |
| 5 | **Performance review**<br>Every quarter | *No model: rule, review or person* | Organic visits vs forecast<br>Bookings from the page<br>Days since advice checked | · |

## Stage by stage

### 1. Content plan (Every month)

- **Who and what:** SEO specialist: pick pages with most demand to write.
- **Systems:** Web analytics, Content management system.
- **Data in:** Search volume by destination and language; Route list and new launches; Existing page traffic.
- **Model:** predicts *Organic visits per page in next 90 days* with time-series forecast of search demand. Output: Ranked page list with expected visits.
- **Decision gate:** Expected visits above cut-off? ✓ Add page to the plan · ✗ Leave for next month
- **Writes back:** Content management: page brief queued.

### 2. Draft written (Per page brief)

- **Who and what:** Content editor: genAI drafts the page from approved sources.
- **Systems:** LLM gateway, Content management system.
- **Data in:** Destination facts library; Brand guide; Route and schedule data.
- **Model:** predicts *Draft page in brand voice, facts cited to sources* with LLM with retrieval from approved sources. Output: Draft plus list of uncited claims.
- **Decision gate:** Every fact cited to a source? ✓ Send to editor · ✗ Redraft or editor writes it
- **Writes back:** Content management: draft version.

### 3. Fact and advice check (Before publish)

- **Who and what:** Content editor: check visa, health and entry advice.
- **Systems:** Content management system, LLM gateway.
- **Data in:** Draft page; Official entry requirement source; Copyright check result.
- **Model:** predicts *Claims needing human check (visa, health, safety)* with LLM claim extraction and flagging. Output: Flagged claims per page.
- **Decision gate:** Every advice claim checked? ✓ Approve and translate · ✗ Remove claim, link official source
- **Writes back:** Content management: approved page.

### 4. Translate and publish (After approval)

- **Who and what:** Native-language reviewer: translate, review and publish each language.
- **Systems:** Translation memory, LLM gateway, Content management system.
- **Data in:** Approved source page; Glossary and translation memory.
- **Model:** predicts *Translated page matching approved source* with LLM translation with glossary. Output: Draft translation plus glossary misses.
- **Decision gate:** Native reviewer approved? ✓ Publish page · ✗ Back to translator
- **Writes back:** Website: published page per language; Translation memory: approved segments.

### 5. Performance review (Every quarter)

- **Who and what:** SEO specialist: measure traffic and refresh stale pages.
- **Systems:** Web analytics, Content management system.
- **Data in:** Visits and bookings per page; Page age and last fact check.
- **Model:** none at this step.
- **Decision gate:** Page fresh and earning traffic? ✓ Keep page · ✗ Refresh or retire page
- **Writes back:** Content management: refresh task.

## Human in the loop and fallback

- **Human in the loop:** No page goes live without an editor's approval and a native reviewer for each language; visa and entry advice always links to the official source.
- **Fallback:** Human writers and agency translation on the old timeline.

## KPIs that move

- **Organic traffic:** +25% to destination pages (illustrative)
- **Translation cost per page:** -50% (illustrative)
- **Advice errors found after publish:** 0 per quarter (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** A wrong visa or entry claim is published: a passenger is refused boarding or entry, complaint and legal exposure.
- **False negative:** A good draft is held back for review too long: slower page launch, lost search traffic.
- **Threshold rule:** Any travel advice claim is flagged for a person; when unsure, remove the claim and link the official source.

## Guard rails

- Human review before publish, every language
- Copyright: only licensed images and own text
- Travel advice links to the official source with a check date
- Brand guide and disclosure rules

## Connected flows

- [Digital UC1: Personalised search and offer ranking](11-uc1-personalised-search-and-offer-ranking.md)
- [Customer support UC1: Virtual agent for self-service (GenAI with tools)](08-uc1-virtual-agent-for-self-service-genai-with-tools.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
