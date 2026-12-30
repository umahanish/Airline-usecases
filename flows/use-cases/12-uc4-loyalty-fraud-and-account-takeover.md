# 12 · UC4 Loyalty fraud and account takeover

[Flows index](../README.md) · [Loyalty page](../../docs/12-loyalty.md#uc4-loyalty-fraud-and-account-takeover) · [Interactive explorer](../index.html#12-uc4)

> Stop stolen miles being redeemed for tickets by scoring logins, profile changes and redemptions, and linking accounts that behave as one ring, with a fast appeal for genuine members.

![End-to-end swimlane for Loyalty fraud and account takeover](../svg/12-uc4.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Every login, every change of email, phone or password, every redemption or miles transfer, and a weekly ring scan. |
| Who owns the decision | Loyalty fraud manager |
| Who else acts | Fraud analyst: reviews held redemptions and rings<br>Member services agent: handles appeals and unlocks<br>Security operations: owns login and device signals<br>Payment fraud team: shares device and card signals |
| Systems touched | Loyalty system, Identity and login service, Fraud case tool, PSS reservations |
| Technique | Anomaly detection on logins and redemptions, plus graph links between accounts that share devices, addresses or redemption names. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Business clock, not tied to one flight |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Login**<br>Per login | Login is not the account owner (takeover) | New device for this member<br>Distance from usual login place<br>Failed attempts in last hour<br>Leaked password list match<br>Time since last login | What the session will do<br>Whether the member reports fraud |
| 2 | **Profile change**<br>Per change | Change made by someone other than the owner | Change shortly after risky login<br>Email domain age<br>Several fields changed at once<br>Balance on the account | Redemption that may follow<br>Owner noticing the change |
| 3 | **Redemption or transfer**<br>Per redemption | Redemption is fraudulent | Passenger not the member or usual nominee<br>Departure within 72 hours<br>Balance drained in one go<br>Recent profile change<br>Device linked to other flagged accounts | Whether the trip is flown<br>Owner's later complaint |
| 4 | **Ring scan**<br>Every week | Account belongs to a fraud ring | Accounts sharing a device<br>Same award passenger across accounts<br>Miles pooled to one account<br>Links to confirmed fraud | New accounts the ring will open |
| 5 | **Appeal and feedback**<br>Within 24h of a block | *No model: rule, review or person* | Reasons for the block<br>Identity verified or not<br>Appeal outcome | · |

## Stage by stage

### 1. Login (Per login)

- **Who and what:** Identity and login service: score the login for takeover.
- **Systems:** Identity and login service, Loyalty system.
- **Data in:** Device and browser fingerprint; Location and network; Recent failed logins.
- **Model:** predicts *Login is not the account owner (takeover)* with anomaly score on login behaviour. Output: Takeover risk 0 to 100.
- **Decision gate:** Takeover risk above step-up? ✓ Ask for one-time code · ✗ Allow login
- **Writes back:** Login service: step-up challenge; Fraud case tool: risk event.

### 2. Profile change (Per change)

- **Who and what:** Fraud analyst: score change of email, phone or password.
- **Systems:** Loyalty system, Identity and login service.
- **Data in:** Change requested; Login risk from stage 1; Contact details history.
- **Model:** predicts *Change made by someone other than the owner* with classifier on change patterns. Output: Hostile-change probability.
- **Decision gate:** Change looks hostile? ✓ Hold redemptions 24h, alert · ✗ Apply change, notify old contact
- **Writes back:** Loyalty system: redemption hold flag; Old email: change notice sent.

### 3. Redemption or transfer (Per redemption)

- **Who and what:** Fraud analyst: score a ticket redemption or miles transfer.
- **Systems:** Loyalty system, PSS reservations, Fraud case tool.
- **Data in:** Redemption details; Passenger names on the award; Account history.
- **Model:** predicts *Redemption is fraudulent* with gradient-boosted classifier. Output: Fraud probability with top reasons.
- **Decision gate:** Fraud risk above review level? ✓ Hold award for analyst · ✗ Issue award ticket
- **Writes back:** PSS: award ticket issued or held; Fraud case tool: case opened.

### 4. Ring scan (Every week)

- **Who and what:** Fraud analyst: find accounts linked into fraud rings.
- **Systems:** Data lakehouse, Fraud case tool.
- **Data in:** Shared devices, addresses and names; Confirmed fraud cases; Partner earn transactions.
- **Model:** predicts *Account belongs to a fraud ring* with graph community detection and scoring. Output: Ring id and risk per account.
- **Decision gate:** Ring confirmed by analyst? ✓ Freeze linked accounts · ✗ Watch list only
- **Writes back:** Loyalty system: account freeze; Fraud case tool: ring case.

### 5. Appeal and feedback (Within 24h of a block)

- **Who and what:** Member services agent: member appeals a block or held award.
- **Systems:** Fraud case tool, Loyalty system.
- **Data in:** Member appeal; Identity check result; Case reasons.
- **Model:** none at this step.
- **Decision gate:** Member verified as owner? ✓ Release award, restore miles · ✗ Keep block, escalate
- **Writes back:** Loyalty system: block released; Model training set: confirmed label.

## Human in the loop and fallback

- **Human in the loop:** Analysts decide every held award and every freeze; members can appeal any block and get a reply within 24 hours (illustrative).
- **Fallback:** Static rules: step-up on new device, hold redemptions for 24 hours after a contact change.

## KPIs that move

- **Fraud losses:** -45% in miles stolen (illustrative)
- **Genuine redemptions held:** Under 0.5% (illustrative)
- **Appeal resolution time:** Under 24 hours (illustrative)

## Cost of a wrong decision

**Both errors cost about the same.**

- **False positive:** Genuine member blocked or award held: a top-tier member misses a trip, complains, may leave the programme.
- **False negative:** Fraud passes: miles stolen, member reimbursed, ticket flown by a fraudster, trust in the programme damaged.
- **Threshold rule:** Step up before blocking; hold awards only above a high score, and lower the bar when departure is within 72 hours.

## Guard rails

- Automated blocks need a fast appeal route
- No scoring on nationality or protected attributes
- Analyst approves every account freeze
- Device data under privacy rules and retention limits

## Connected flows

- [Finance UC1: Payment fraud detection](07-uc1-payment-fraud-detection.md)
- [Digital UC3: Search and booking anomaly and bot detection](11-uc3-search-and-booking-anomaly-and-bot-detection.md)
- [Customer support UC2: Agent assist for human agents](08-uc2-agent-assist-for-human-agents.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
