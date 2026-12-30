# 11 · UC3 Search and booking anomaly and bot detection

[Flows index](../README.md) · [Digital page](../../docs/11-digital-and-e-commerce.md#uc3-search-and-booking-anomaly-and-bot-detection) · [Interactive explorer](../index.html#11-uc3)

> Spot scraping bots that flood shopping and fake bookings that hold seats without ever ticketing, with time limits that tighten as departure gets closer.

![End-to-end swimlane for Search and booking anomaly and bot detection](../svg/11-uc3.svg)

## The template

| Question | Answer |
|---|---|
| What starts it | Every shopping request and every unticketed booking hold; re-checked when a hold nears its time limit and in the last week before departure. |
| Who owns the decision | Digital security lead |
| Who else acts | Digital security lead: owns bot rules and blocking thresholds<br>Revenue analyst: watches held seats on tight flights<br>Travel agency desk: handles complaints from blocked agents<br>Contact centre: helps genuine customers caught by a block |
| Systems touched | Bot protection service, Shopping engine, PSS reservations, Web and API logs |
| Technique | Anomaly detection on traffic patterns (bought bot protection) plus an in-house classifier for booking holds that will never ticket. |
| Maturity, wave, risk | Proven, Wave 1, Tier 4: internal |
| Clock | Minutes from scheduled departure |

## Horizon ladder: one target per horizon

Each horizon predicts something different with what is known at that moment. Training a horizon on a feature from its *not yet known* column is target leakage: great offline scores, useless in production.

| # | Horizon | Predicts | Known at this horizon | Not yet known |
|---|---|---|---|---|
| 1 | **Search traffic**<br>T-330d to T-1d | Session is automated (bot), not a person | Requests per minute per device<br>Look-to-book ratio for the source<br>Fingerprint seen on many accounts<br>Mouse and touch patterns<br>Routes searched in sequence | Whether this session books<br>Who runs the source |
| 2 | **Booking hold made**<br>T-330d to T-7d | Hold will never ticket (fake hold) | Name patterns (repeats, test names)<br>Holds per device or agency today<br>Payment attempted or not<br>Seats held vs seats left<br>Bot score of the session | Whether the hold tickets<br>Final load factor |
| 3 | **Close-in holds**<br>T-7d to T-1d | Held seats released unsold at departure | Held seats as share of seats left<br>Days to departure<br>Expected close-in demand<br>Fake-hold score from stage 2 | Who shows up<br>Late group releases |
| 4 | **After departure**<br>T+1d to T+30d | *No model: rule, review or person* | Genuine customers blocked<br>Seats recovered from fake holds<br>Look-to-book trend | · |

## Stage by stage

### 1. Search traffic (T-330d to T-1d)

- **Who and what:** Bot protection service: score each session for automated traffic.
- **Systems:** Bot protection service, Shopping engine, Web and API logs.
- **Data in:** Request rate per IP and device; Browser and header fingerprint; API key and partner id.
- **Model:** predicts *Session is automated (bot), not a person* with anomaly detection on traffic patterns. Output: Bot score 0 to 100 per session.
- **Decision gate:** Bot score above block level? ✓ Challenge or throttle source · ✗ Serve results normally
- **Writes back:** Bot protection: block or throttle rule; Shopping engine: cached results for bots.

### 2. Booking hold made (T-330d to T-7d)

- **Who and what:** Shopping engine (automatic): score a new unticketed hold.
- **Systems:** PSS reservations, Payment gateway.
- **Data in:** New PNR and time limit; Passenger names; Payment attempts on the hold.
- **Model:** predicts *Hold will never ticket (fake hold)* with gradient-boosted classifier on hold features. Output: Fake-hold probability per PNR.
- **Decision gate:** Fake-hold risk high? ✓ Shorten the time limit · ✗ Keep standard time limit
- **Writes back:** PSS: ticketing time limit on the PNR.

### 3. Close-in holds (T-7d to T-1d)

- **Who and what:** Revenue analyst: review held seats on tight flights.
- **Systems:** PSS reservations, RM system.
- **Data in:** Unticketed holds per flight; Close-in demand from RM; Seats left per cabin.
- **Model:** predicts *Held seats released unsold at departure* with flight-level roll-up of hold scores. Output: Expected spoiled seats per flight.
- **Decision gate:** Holds block close-in demand? ✓ Cancel risky holds, resell · ✗ Leave holds to time limit
- **Writes back:** PSS: hold cancelled, seats back to stock; RM system: seats available.

### 4. After departure (T+1d to T+30d)

- **Who and what:** Digital security lead: check blocks and holds against outcomes.
- **Systems:** Data lakehouse, Web and API logs.
- **Data in:** Blocked sources and complaints; Holds cancelled and resold; Seats flown empty.
- **Model:** none at this step.
- **Decision gate:** Genuine blocks under limit? ✓ Keep thresholds · ✗ Loosen rules, retrain
- **Writes back:** Bot protection: threshold settings.

## Human in the loop and fallback

- **Human in the loop:** Security lead approves new block rules; the revenue analyst decides any hold cancellation on a flight and agencies have a named contact to appeal.
- **Fallback:** Fixed rate limits per source and the standard ticketing time limit from fare rules.

## KPIs that move

- **Look-to-book ratio:** Improves from 1,200:1 to 700:1 (illustrative)
- **Seats lost to fake holds:** -60% on peak flights (illustrative)
- **Genuine customers blocked:** Under 0.05% of sessions (illustrative)

## Cost of a wrong decision

**False positive is costlier.**

- **False positive:** Genuine customer or agency blocked or hold cancelled: lost booking, complaint, partner relationship damaged.
- **False negative:** Bot keeps scraping or fake hold keeps seats: higher shopping cost, seats fly empty or sell lower.
- **Threshold rule:** Challenge or throttle before blocking; cancel a hold only when risk is high and close-in demand would buy the seats.

## Guard rails

- Hold cancellation follows published ticketing time limits
- Blocked agencies and customers have a fast appeal route
- Log every block with reason and rule version

## Connected flows

- [Commercial UC1: Demand forecasting for revenue management](05-uc1-demand-forecasting-for-revenue-management.md)
- [Finance UC1: Payment fraud detection](07-uc1-payment-fraud-detection.md)
- [Loyalty UC4: Loyalty fraud and account takeover](12-uc4-loyalty-fraud-and-account-takeover.md)

---
*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). Sandline Air is fictional; every number is illustrative.*
