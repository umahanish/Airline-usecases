# 12 · UC2 Next best offer for earn and burn

[Flows index](../README.md) · [Loyalty page](../../docs/12-loyalty.md#uc2-next-best-offer-for-earn-and-burn) · [Interactive explorer](../index.html#12-uc2)

> Pick the one earn or burn offer worth showing each member in each channel, so members use their miles and partners get relevant customers, without flooding inboxes.

![End-to-end swimlane for Next best offer for earn and burn](../svg/12-uc2.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Weekly campaign build, a member opening the app or website, and miles approaching expiry. |
| Who owns the decision | Head of loyalty marketing |
| Who else acts | Loyalty marketing manager: owns offer catalogue and caps<br>Partner manager: brings bank, hotel and car partner offers<br>Privacy officer: checks consent per channel<br>Finance partner: watches redemption cost and liability |
| Systems touched | Loyalty system, Campaign tool, Customer data platform, Partner offer feed |
| Technique | Recommender for candidate offers, then a contextual bandit per channel that chooses which one to show, with frequency caps. |
| Maturity, wave, risk | Proven, Wave 2, Tier 3: customer-facing |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Weekly campaign build**<br>Every week | Offer clicked and taken within 14 days | Miles balance and expiry date<br>Past redemptions and earn sources<br>Home city and routes flown<br>Emails received this month<br>Email consent | Whether the email is opened<br>Next trip plans |
| 2 | **In-app moment**<br>Per session | Offer taken in this session | Upcoming trip and destination<br>Days to that trip<br>Screen the member is on<br>Offers already declined<br>Balance enough for a reward | Whether they redeem today<br>Partner stock at the destination |
| 3 | **Miles near expiry**<br>60 days before expiry | Member redeems or earns before expiry | Miles expiring and date<br>Cheapest reward they can afford<br>Earned anything in last 12 months<br>Past response to expiry emails | Activity that would extend expiry<br>Redemption before expiry |
| 4 | **Learning review**<br>Every month | *No model: rule, review or person* | Redemption rate vs holdout<br>Partner revenue per member<br>Unsubscribe rate by offer type | · |

## Stage by stage

### 1. Weekly campaign build (Every week)

- **Who and what:** Loyalty marketing manager: choose an email offer per member.
- **Systems:** Campaign tool, Loyalty system, Partner offer feed.
- **Data in:** Member profile and balance; Redemption catalogue; Partner offers and budgets.
- **Model:** predicts *Offer clicked and taken within 14 days* with recommender ranking candidate offers. Output: Top three offers with expected value.
- **Decision gate:** Consent and frequency cap OK? ✓ Schedule top offer · ✗ Skip member this week
- **Writes back:** Campaign tool: offer per member; Offer log: shown and taken.

### 2. In-app moment (Per session)

- **Who and what:** Campaign tool (automatic): choose an in-app offer in real time.
- **Systems:** Mobile app, Loyalty system, Customer data platform.
- **Data in:** App session context; Upcoming booked trip; Offers seen this week.
- **Model:** predicts *Offer taken in this session* with contextual bandit across offers. Output: Chosen offer with explore share.
- **Decision gate:** Offer relevant to booked trip? ✓ Show trip offer (hotel, car) · ✗ Show general burn offer
- **Writes back:** Mobile app: offer card; Offer log: shown and taken.

### 3. Miles near expiry (60 days before expiry)

- **Who and what:** Loyalty marketing manager: nudge members to burn before miles expire.
- **Systems:** Loyalty system, Campaign tool.
- **Data in:** Miles due to expire; Low-cost rewards available; Member activity.
- **Model:** predicts *Member redeems or earns before expiry* with propensity model. Output: Probability of acting on the nudge.
- **Decision gate:** Nudge likely to change action? ✓ Send expiry nudge · ✗ Send standard notice only
- **Writes back:** Campaign tool: expiry nudge; Loyalty system: notice sent date.

### 4. Learning review (Every month)

- **Who and what:** Data scientist: measure uplift, unsubscribes and partner revenue.
- **Systems:** Data lakehouse, Campaign tool.
- **Data in:** Offers shown, taken and ignored; Unsubscribes by campaign; Holdout results.
- **Model:** none at this step.
- **Decision gate:** Unsubscribes inside the cap? ✓ Keep policy · ✗ Tighten caps, retire offers
- **Writes back:** Campaign tool: offer policy and caps.

## Human in the loop and fallback

- **Human in the loop:** Marketing manager approves the catalogue and frequency caps; partner offers need partner manager sign-off; the bandit only picks among approved offers.
- **Fallback:** Fixed monthly newsletter with the same featured offers for every member in a tier.

## KPIs that move

- **Redemption rate:** +8% vs holdout (illustrative)
- **Partner revenue per member:** +5% (illustrative)
- **Email unsubscribe rate:** Under 0.2% per send (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Irrelevant offer sent: member unsubscribes and the channel is lost for every future offer.
- **False negative:** Relevant offer not shown: miles sit unused and partner revenue is missed this week.
- **Threshold rule:** Send only when expected value beats a set bar and caps allow; a lost email channel costs more than one missed offer.

## Guard rails

- Marketing consent per channel
- Frequency caps per member per week
- No offers on protected attributes
- Partner offers shown as partner offers

## Connected flows

- [Loyalty UC1: Member churn and tier-drop prediction](12-uc1-member-churn-and-tier-drop-prediction.md)
- [Loyalty UC3: Breakage and liability forecasting](12-uc3-breakage-and-liability-forecasting.md)
- [Commercial UC4: Ancillary offer and bundle personalisation](05-uc4-ancillary-offer-and-bundle-personalisation.md)
- [Digital UC1: Personalised search and offer ranking](11-uc1-personalised-search-and-offer-ranking.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
