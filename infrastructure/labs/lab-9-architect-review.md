# Lab 9: Architect review

[Labs](README.md) · previous: [Lab 8](lab-8-deploy-to-cloud.md) · [Case drills](../../docs/17-case-drills.md)

**Goal:** defend the platform you built the way a hiring panel or an architecture board would test
it: in full sentences, with numbers, trade-offs and the risk you are accepting. **Time:** 60
minutes. **Cost:** free. Work alone or in pairs; one person asks, one answers, then swap.

## How to answer

Answer each question out loud in two to four sentences: the decision, the reason, the number behind
it, and what would change your mind. Short answers ("we'd use Kafka") score low on a real panel; the
reasoning is what is being tested.

## The questions

**Business and money**

1. The CFO asks what the delay model is worth. Use lab 2's `cost_per_1000_flights_model_usd` and
   `_rule_usd` and say which costs you assumed and who should agree them.
2. Run `python3 tools/size_platform.py`. Which input moves the monthly model bill most? Change it and
   give the new cost per conversation.
3. Revenue management wants to overbook more on leisure routes because of the new competitor. What
   does lab 6 tell you, and what would you put in place before the model is retrained?

**Data and ML**

4. Explain data drift and concept drift with the two lab 6 scenarios, and say which monitor fired
   first for each and why.
5. Why do training and live scoring read features from one definition? What breaks if they do not?
6. A team wants to skip the calibration step because AUC is the same without it. What do you say?

**GenAI**

7. The agent sometimes hands off a question that the policy does answer. Is that a bug? What would you
   measure before changing anything?
8. Why does the flight status reply come from the delay service and not from the model?
9. A product owner wants the agent to approve compensation under 200 USD by itself. Walk through the
   risk tier, the controls you would need, and your recommendation.

**Platform and security**

10. Where can a customer's question be processed when the gateway calls Claude on each cloud, and
    what does your residency ADR say about it?
11. Name three places in this platform where a key or password could have leaked, and how each was
    avoided.
12. When would you replace Redis Streams with a Kafka-compatible service? Name the signal, not the
    fashion.

**The executive pitch**

13. You have two minutes with the airline's COO. Pitch the first wave: what they get in nine months,
    what it costs (illustrative), what you need from them, and the one risk you want them to own.

## Score yourself

| Score | What it sounds like |
|---|---|
| 1 | A product name or a single word |
| 2 | A correct answer with no reason |
| 3 | The decision and the reason in full sentences |
| 4 | Plus a number from the labs or the sizing tool |
| 5 | Plus the trade-off you accept and what would change your mind |

Aim for 4 on every question. Keep your answers for question 13: it becomes the opening of the next
weekly drill.
