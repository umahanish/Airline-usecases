# 07 · UC1 Payment fraud detection

[Flows index](../README.md) · [Finance page](../../docs/07-finance.md#uc1-payment-fraud-detection) · [Interactive explorer](../index.html#07-uc1)

> Score every card payment for fraud at booking, re-check before the passenger flies, and learn from chargebacks that arrive months later.

![End-to-end swimlane for Payment fraud detection](../svg/07-uc1.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | A card payment is authorised on any direct channel; re-scored when the booking changes and again from check-in open. |
| Who owns the decision | Payments fraud manager |
| Who else acts | Fraud analyst: reviews held bookings and decides<br>Payments fraud manager: sets the review and decline lines<br>Airport agent: checks the card and identity when flagged<br>Customer: can ask for a person to review a decline |
| Systems touched | Payment gateway, Fraud platform, PSS reservations, DCS (departure control) |
| Technique | Real-time gradient boosting on booking and payment signals, plus graph links between bookings, cards, devices and emails. |
| Maturity, wave, risk | Proven, Wave 1, Tier 2: people decisions or EU AI Act high-risk |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Payment at booking**<br>Booking to T-2h | Booking ends in a fraud chargeback | Hours from booking to departure<br>Card country vs point of sale<br>Passenger name vs cardholder<br>Device, IP and email age<br>Links to past fraud in the graph<br>One-way, high-value, last-minute | Chargeback outcome (30 to 120 days)<br>Whether the passenger checks in<br>Identity seen at the airport |
| 2 | **Manual review**<br>Within 2 hours of hold | *No model: rule, review or person* | Step-up passed or failed<br>Linked bookings in the graph<br>Customer history with the airline | Chargeback outcome |
| 3 | **Before the flight**<br>T-24h to T-60m | Ticketed booking is fraud, before it flies | Changes after ticketing<br>Passport country vs card country<br>New fraud links since booking<br>Checked in online or at the airport<br>Everything from stage 1 | Chargeback outcome<br>Whether the cardholder disputes |
| 4 | **Chargeback labels**<br>T+30d to T+120d | *No model: rule, review or person* | Fraud caught and missed<br>Good customers declined<br>Chargeback cost | · |

## Stage by stage

### 1. Payment at booking (Booking to T-2h)

- **Who and what:** Fraud platform (automatic): score the payment before the ticket issues.
- **Systems:** Payment gateway, Fraud platform, PSS reservations.
- **Data in:** Booking and itinerary; Card and payment attributes (tokenised); Device and IP signals; Graph of past bookings.
- **Model:** predicts *Booking ends in a fraud chargeback* with gradient boosting plus graph features. Output: Fraud probability with top reasons.
- **Decision gate:** Score below the review line? ✓ Issue the ticket · ✗ Hold for review or step-up
- **Writes back:** Payment gateway: approve, step-up or hold; PSS: ticketing on hold.

### 2. Manual review (Within 2 hours of hold)

- **Who and what:** Fraud analyst: review the held booking and its reasons.
- **Systems:** Fraud platform, PSS reservations.
- **Data in:** Score and top reasons; Step-up authentication result; Customer contact if needed.
- **Model:** none at this step.
- **Decision gate:** Analyst confirms genuine? ✓ Release the ticket · ✗ Cancel, refund, block card
- **Writes back:** PSS: ticket issued or cancelled; Fraud platform: analyst decision as label.

### 3. Before the flight (T-24h to T-60m)

- **Who and what:** Airport agent: re-score ticketed bookings at check-in.
- **Systems:** Fraud platform, DCS.
- **Data in:** Check-in and passport data; Name or date changes; New chargebacks in the graph.
- **Model:** predicts *Ticketed booking is fraud, before it flies* with same model, pre-flight feature set. Output: Fraud probability and change since booking.
- **Decision gate:** Still below the review line? ✓ Passenger flies as normal · ✗ Card and ID check at the desk
- **Writes back:** DCS: card check flag on the booking.

### 4. Chargeback labels (T+30d to T+120d)

- **Who and what:** Payments fraud manager: join chargebacks and false declines.
- **Systems:** Fraud platform, Data lakehouse, Model registry.
- **Data in:** Chargebacks with reason codes; Declined customers who complained; Analyst decisions.
- **Model:** none at this step.
- **Decision gate:** Loss and declines in band? ✓ Keep the lines · ✗ Retune lines, retrain
- **Writes back:** Model registry: catch rate and false decline rate.

## Human in the loop and fallback

- **Human in the loop:** Held bookings go to an analyst; a customer can ask for a person to review a decline; the airport check is done by an agent.
- **Fallback:** Card issuer authentication (step-up) on every payment above a value limit, plus a manual watch list.

## KPIs that move

- **Chargeback rate:** 0.08% of card sales (illustrative)
- **False decline rate:** Under 0.3% of good payments (illustrative)
- **Bookings sent to review:** 1.5% (illustrative)

## Cost of a wrong decision

**Both errors cost about the same.**

- **False positive:** Decline a good customer: the fare and their future trips lost, plus a complaint.
- **False negative:** Accept fraud: chargeback of the fare plus a fee, and the seat could have been sold.
- **Threshold rule:** Put both in money per score band and set the line where they meet; review the middle band, never auto-decline it.

## Guard rails

- PCI DSS: the model sees tokens, never card numbers
- GDPR automated decisions: a person can review a decline
- No nationality as a feature

## Connected flows

- [Finance UC2: Revenue accounting reconciliation and anomaly detection](07-uc2-revenue-accounting-reconciliation-and-anomaly-detection.md)
- [Digital UC3: Search and booking anomaly and bot detection](11-uc3-search-and-booking-anomaly-and-bot-detection.md)
- [Loyalty UC4: Loyalty fraud and account takeover](12-uc4-loyalty-fraud-and-account-takeover.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
