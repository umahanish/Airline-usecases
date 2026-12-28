# Sizing and cost: from departures and conversations to pods, tokens and money

[Infrastructure](README.md) · [Architecture](architecture.md) · [Cloud map](cloud-map.md) · [Residency](residency.md) · [Labs](labs/README.md)

Every number on this page is **illustrative**: an assumption to defend in a drill, not a benchmark.
Rerun the tool with your own numbers:

```bash
cd infrastructure
python3 tools/size_platform.py --departures 600 --conversations 50000
```

With the defaults (a hub carrier with 600 departures a day and 50,000 virtual agent conversations):

| Result | Value | What it tells the architect |
|---|---|---|
| Delay events at peak | about 1 per second | The stream is tiny; two delay-service pods are for availability, not load |
| Bookings scored per hourly run | 360,000 | The batch job fits in one pod in minutes |
| Gateway calls at peak | about 15 per second | Ask for model quota before go-live, not after |
| Model cost per month | about 14,000 USD | The biggest line in the platform bill |
| Model cost per conversation | about 0.009 USD | The number finance will ask for |
| Share from the large tier | about 98% | Routing more calls to the small tier is the first cost lever |

Model prices in the tool are Anthropic's first-party list prices (Claude Haiku 5.5: 0.10 USD per
million input tokens, 0.50 output; Claude Opus 5.6: 4 and 20). Bedrock and the Agent Platform set
their own prices, so check the cloud's price page for your ADR.

## Service levels to start from (illustrative)

| Service | SLO | Why this number |
|---|---|---|
| Delay prediction | 99.5% of events scored within 5 seconds | The operations centre plans in minutes, not seconds |
| No-show forecast | Every hourly run finishes within 15 minutes | Revenue management reviews overbooking a few times a day |
| Virtual agent | 99.9% available; 95% of turns answered within 4 seconds | Customers leave a slow chat; a disruption day brings the peak |
| Recovery optimiser | A plan within 30 seconds of a request | A controller waits for it |

## The cost levers, in the order to try them

1. **Route by tier:** classification and labels on the small model; only answers on the large one.
2. **Cache:** the gateway answers repeat questions from Redis for an hour; disruption days repeat a lot.
3. **Fewer tokens in:** send the two best policy sections, not five.
4. **Budgets per team:** the gateway refuses calls once a team's daily tokens are spent.
5. **Scale to zero what can wait:** the batch jobs run as Kubernetes Jobs, so nothing idles.
6. **Tear down the class environment the same day:** the cluster, the NAT gateway and the managed
   databases cost money every hour they exist ([lab 8](labs/lab-8-deploy-to-cloud.md)).
