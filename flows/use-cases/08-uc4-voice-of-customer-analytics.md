# 08 · UC4 Voice of customer analytics

[Flows index](../README.md) · [Customer support page](../../docs/08-customer-support.md#uc4-voice-of-customer-analytics) · [Interactive explorer](../index.html#08-uc4)

> Turn surveys, contacts, social posts and reviews into topics and NPS drivers, so leadership sees why satisfaction moved and who owns the fix.

![End-to-end swimlane for Voice of customer analytics](../svg/08-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Daily feed of new surveys, contact reasons and posts; monthly driver review for the customer experience board. |
| Who owns the decision | Head of customer experience |
| Who else acts | Customer insight analyst: reviews topics and drivers<br>Line owners (ground, catering, digital): own the fixes<br>Privacy officer: approves the anonymisation step<br>Leadership: picks which drivers to fund |
| Systems touched | Survey platform, Contact-centre platform, Social listening feed, Data lakehouse, BI dashboards |
| Technique | PII redaction, topic modelling and sentiment, key-driver analysis against NPS, and LLM summaries with example quotes. |
| Maturity, wave, risk | Proven, Wave 2, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Daily ingest**<br>Every day | Personal data spans to remove | Free text<br>Channel and touchpoint<br>Route and cabin (not name)<br>Survey score if given | Topic<br>Driver weight |
| 2 | **Weekly topics**<br>Every week | Topic and sentiment per comment | Comment text embeddings<br>Sentiment per comment<br>Touchpoint and route<br>Volume vs last 8 weeks | Which topics move NPS<br>Cause inside the operation |
| 3 | **Monthly drivers**<br>Every month | NPS points explained by each driver | NPS per respondent<br>Topics each respondent raised<br>On-time and bag performance on their flight | Effect of the fix |
| 4 | **Fix check**<br>Quarter after fix | *No model: rule, review or person* | Topic share change<br>NPS change on affected touchpoint | · |

## Stage by stage

### 1. Daily ingest (Every day)

- **Who and what:** Data engineer: collect feedback and remove personal data.
- **Systems:** Data lakehouse, LLM gateway.
- **Data in:** Survey answers; Contact reasons and summaries; Social posts and reviews.
- **Model:** predicts *Personal data spans to remove* with named-entity PII redaction. Output: Redacted text with redaction count.
- **Decision gate:** Personal data removed? ✓ Load to analysis zone · ✗ Quarantine the record
- **Writes back:** Lakehouse: anonymised feedback table.

### 2. Weekly topics (Every week)

- **Who and what:** Customer insight analyst: group comments into topics and trends.
- **Systems:** Data lakehouse, BI dashboards.
- **Data in:** Anonymised feedback; Operational events (delays, bag issues).
- **Model:** predicts *Topic and sentiment per comment* with embedding clustering + LLM topic labels. Output: Topic share and week-on-week change.
- **Decision gate:** Topic spike above baseline? ✓ Alert the line owner · ✗ Keep in weekly report
- **Writes back:** BI dashboards: topic trends.

### 3. Monthly drivers (Every month)

- **Who and what:** Head of customer experience: find what moves NPS and summarise it.
- **Systems:** BI dashboards, LLM gateway.
- **Data in:** NPS by touchpoint; Topic shares; Operational KPIs.
- **Model:** predicts *NPS points explained by each driver* with key-driver regression + LLM summary. Output: Ranked drivers with quotes and confidence.
- **Decision gate:** Driver owned and funded? ✓ Assign fix to the line owner · ✗ Watch next month
- **Writes back:** Action tracker: fix with owner and date.

### 4. Fix check (Quarter after fix)

- **Who and what:** Customer insight analyst: check the topic fell after the fix.
- **Systems:** Data lakehouse.
- **Data in:** Topic volume before and after; NPS before and after.
- **Model:** none at this step.
- **Decision gate:** Topic down after the fix? ✓ Close the action · ✗ Reopen with the line owner
- **Writes back:** Action tracker: closed or reopened.

## Human in the loop and fallback

- **Human in the loop:** Analysts check topic labels and drivers before they reach leadership; leadership chooses which fixes to fund.
- **Fallback:** Survey scores and manual sampling of comments by the insight team.

## KPIs that move

- **NPS drivers found and fixed:** 3 per quarter (illustrative)
- **Time to spot a new issue:** Days, was weeks (illustrative)
- **NPS:** +4 points in a year (illustrative)

## Cost of a wrong decision

**Both errors cost about the same.**

- **False positive:** A loud topic called a driver: money spent fixing something that does not move satisfaction.
- **False negative:** A real driver missed: the cause of falling satisfaction stays hidden for months.
- **Threshold rule:** Fund a fix only when the driver holds across two months and channels; alert early on spikes but do not fund on one.

## Guard rails

- Anonymise before analysis
- No profiling of named customers
- Quotes shown without names or booking codes

## Connected flows

- [Customer support UC1: Virtual agent for self-service (GenAI with tools)](08-uc1-virtual-agent-for-self-service-genai-with-tools.md)
- [Customer support UC2: Agent assist for human agents](08-uc2-agent-assist-for-human-agents.md)
- [Loyalty UC1: Member churn and tier-drop prediction](12-uc1-member-churn-and-tier-drop-prediction.md)
- [Data office UC1: Customer 360 and identity resolution](13-uc1-customer-360-and-identity-resolution.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
