"""The customer virtual agent with tool calls, plus claim triage (Tier 3: customer-facing GenAI).

  customer ──► input screen ──► intent (gateway, small tier) ──► one tool ──► reply with sources
                                                                   │
              flight_status  ──► delay-service (read)              │
              rebooking      ──► schedule + delay risk (read; the change itself needs the customer's yes)
              claim          ──► triage (gateway) ──► claims table, status pending_review ──► a person decides
              policy_question──► retrieval ──► answer (gateway, large tier) ──► grounding check
              human_agent    ──► hand-off

Design rules the code follows:
- Read tools are open; write tools need a human step: a claim is only ever *created* for review.
- Facts (status, times, money) come from systems, never from the model. The model routes, labels and
  explains policy, and every policy answer must cite a section it was given, or the agent hands off.
- The customer is told they are talking to an AI assistant.
- Only intent and tool names are logged; the conversation text is not stored in the audit table.

HTTP on port 8080:
  GET  /health
  POST /chat                    {"session_id", "message", "flight_id"?}
  GET  /claims                  the review queue (staff only in production: put sign-in in front)
  POST /claims/{id}/decision    {"decision": "approved"|"rejected", "reviewer"}
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Any

from .config import Settings, lake_path, settings
from .retrieval import Index, load
from .store import database
from .train import read_csv
from .web import Router, call, log, serve

DISCLOSURE = "You are chatting with an AI assistant. A person on our team can take over at any time."
FLIGHT = re.compile(r"\bXX\d{3,5}\b", re.IGNORECASE)
MIN_RETRIEVAL_SCORE = 1.5   # below this, the documents do not cover the question: hand off
DOC_TAG = re.compile(r" ?\[doc:[^\]]{1,200}\]")  # a citation tag, removed from the reply
URGENT = re.compile(r"overnight|hotel|wheelchair|medical|stranded", re.IGNORECASE)


@dataclass
class Turn:
    """What one turn has found so far: the handlers fill it in."""

    session: str
    message: str
    flight_id: str
    reply: str = ""
    tools: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    handoff: bool = False

INTENTS = """TASK=classify
Reply with one label from LABELS and nothing else.
LABELS:
- claim: claim compensation reimburse money complaint lost damaged refund back
- rebooking: rebook change another next different date switch alternative move
- flight_status: status on time late delayed delay departure leave flight
- policy_question: policy allowance baggage bag kg allowed rules assistance wheelchair equipment fare
- human_agent: human person speak talk somebody staff"""

CLAIM_TYPES = """TASK=classify
Reply with one label from LABELS and nothing else.
LABELS:
- delay_compensation: delay delayed late hours compensation missed connection
- baggage: bag baggage luggage suitcase lost damaged wheel
- refund: refund cancel cancelled money back ticket
- other: other"""

ANSWER = """TASK=answer
You are an airline's customer assistant. Answer the question using only the CONTEXT blocks.
Write two or three short sentences, and end with the source in square brackets, for example [doc:baggage#damaged-baggage].
If the CONTEXT does not answer the question, reply exactly: HANDOFF"""


class Agent:
    def __init__(self, s: Settings, db: Any = None, index: Index | None = None) -> None:
        self.s = s
        self.db = db if db is not None else database(s.database_url)
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.index = index or Index(load(os.getenv("KNOWLEDGE_DIR", os.path.join(here, "knowledge"))))

    # --- tools --------------------------------------------------------------------------------
    def llm(self, tier: str, system: str, prompt: str, max_tokens: int = 300) -> dict[str, Any]:
        return call("POST", f"{self.s.gateway_url}/v1/complete",
                    {"team": "customer-support", "tier": tier, "system": system, "prompt": prompt, "max_tokens": max_tokens},
                    timeout=self.s.llm_timeout_s + 5)

    def classify(self, system: str, text: str, allowed: list[str], default: str) -> str:
        out = self.llm("small", system, text, max_tokens=10)
        if out.get("blocked"):
            return "blocked"
        label = (out.get("text") or "").strip().split()[0].strip(".,:").lower() if out.get("text") else ""
        return label if label in allowed else default

    def flight_status(self, flight_id: str) -> dict[str, Any]:
        return call("GET", f"{self.s.delay_url}/flights/{flight_id}")

    def alternatives(self, flight_id: str) -> list[dict[str, Any]]:
        _, schedule = read_csv(lake_path(self.s.lake_dir, "schedule", "upcoming"))
        mine = next((f for f in schedule if f["flight_id"] == flight_id), None)
        if mine is None:
            return []
        options = []
        for f in schedule:
            if f["destination"] == mine["destination"] and f["flight_id"] != flight_id:
                try:
                    risk = call("GET", f"{self.s.delay_url}/flights/{f['flight_id']}")["band"]
                except RuntimeError:
                    risk = "unknown"
                options.append({"flight_id": f["flight_id"], "departure_hour": int(f["departure_hour"]), "delay_risk": risk})
        return sorted(options, key=lambda o: (o["delay_risk"] != "on time expected", o["departure_hour"]))[:3]

    # --- one turn -----------------------------------------------------------------------------
    def chat(self, body: dict[str, Any]) -> dict[str, Any]:
        session = str(body.get("session_id") or "anonymous")[:64]
        message = str(body.get("message", ""))[:2000]
        if not message.strip():
            raise ValueError("message is empty")
        found = FLIGHT.search(message)
        flight_id = (str(body.get("flight_id") or "") or (found.group(0) if found else "")).upper()
        intent = self.classify(INTENTS, message, ["claim", "rebooking", "flight_status", "policy_question", "human_agent"], "human_agent")
        turn = Turn(session=session, message=message, flight_id=flight_id)

        if intent in ("flight_status", "rebooking", "claim") and not flight_id:
            turn.reply = "Which flight is it about? Please give the flight number, for example XX112."
        else:
            handler = {
                "blocked": self.on_blocked,
                "flight_status": self.on_flight_status,
                "rebooking": self.on_rebooking,
                "claim": self.on_claim,
                "policy_question": self.on_policy_question,
            }.get(intent, self.on_handoff)
            handler(turn)

        self.db.insert("agent_events", {"session_id": session, "intent": intent, "tools": ",".join(turn.tools), "handed_off": turn.handoff})
        log("agent_turn", session=session, intent=intent, tools=turn.tools, handed_off=turn.handoff, sources=len(turn.sources))
        return {"reply": turn.reply, "intent": intent, "tools": turn.tools, "sources": turn.sources,
                "handed_off": turn.handoff, "disclosure": DISCLOSURE}

    # --- one handler per intent ---------------------------------------------------------------
    def on_blocked(self, turn: Turn) -> None:
        turn.reply = "I can't help with that request. I can help with flight status, rebooking, claims and our policies."

    def on_handoff(self, turn: Turn, reply: str = "I'm passing you to a colleague, who will reply here.") -> None:
        turn.reply, turn.handoff = reply, True

    def on_flight_status(self, turn: Turn) -> None:
        turn.tools.append("flight_status")
        try:
            st = self.flight_status(turn.flight_id)
        except RuntimeError:
            turn.reply = f"I don't have live information on {turn.flight_id} yet. Please check again in a few minutes."
            return
        turn.reply = (f"Flight {turn.flight_id}: {st['band']}. This is a forecast from live operations data, not a "
                      "confirmed departure time. We will message you if the time changes.")

    def on_rebooking(self, turn: Turn) -> None:
        turn.tools.append("rebooking_options")
        options = self.alternatives(turn.flight_id)
        if not options:
            self.on_handoff(turn, "I couldn't find another flight to that destination. I'm passing you to a colleague.")
            return
        lines = "; ".join(f"{o['flight_id']} at {o['departure_hour']:02d}:00 ({o['delay_risk']})" for o in options)
        turn.reply = (f"Other flights to the same destination: {lines}. Your fare rules decide whether a change is free. "
                      "Tell me which one you want, and I'll ask you to confirm before anything changes.")
        turn.sources = self.top_source("rebooking changing your flight fare fee")

    def on_claim(self, turn: Turn) -> None:
        turn.tools += ["triage_claim", "create_claim"]
        category = self.classify(CLAIM_TYPES, turn.message, ["delay_compensation", "baggage", "refund", "other"], "other")
        priority = "high" if URGENT.search(turn.message) else "normal"
        summary = self.llm("small", "TASK=summarise\nSummarise the customer's claim in one sentence. Leave out personal details.",
                           turn.message, max_tokens=80).get("text") or category
        claim_id = self.db.insert("claims", {"session_id": turn.session, "flight_id": turn.flight_id, "category": category,
                                             "priority": priority, "summary": summary[:500]})
        turn.sources = self.top_source("compensation claims review" if category == "delay_compensation" else turn.message)
        turn.reply = (f"I've opened claim {claim_id} ({category.replace('_', ' ')}). A member of our customer relations team "
                      "reviews every claim and will reply to you. I can't approve payments myself.")

    def on_policy_question(self, turn: Turn) -> None:
        turn.tools.append("search_policies")
        hits = self.index.search(turn.message)
        if not hits or hits[0][0] < MIN_RETRIEVAL_SCORE:
            self.on_handoff(turn, "Our policy documents don't answer that. I'm passing you to a colleague.")
            return
        context = "\n".join(f"[doc:{s.doc_id}]\n{s.text}" for _, s in hits)
        out = self.llm("large", ANSWER, f"CONTEXT:\n{context}\n\nQUESTION: {turn.message}", max_tokens=300)
        text = (out.get("text") or "").strip()
        cited = re.findall(r"\[doc:([^\]]+)\]", text)
        revisions = {s.doc_id: s.revision for _, s in hits}
        # Grounding check: an answer must cite a section it was given, or a person takes over.
        if out.get("blocked") or "HANDOFF" in text or not cited or not set(cited) <= set(revisions):
            self.on_handoff(turn, "I'm not sure our policies cover that exactly. I'm passing you to a colleague.")
            return
        turn.reply = DOC_TAG.sub("", text).strip()
        turn.sources = [f"{c} (revision {revisions[c]})" for c in cited]

    def top_source(self, query: str) -> list[str]:
        hits = self.index.search(query)
        return [hits[0][1].doc_id] if hits else []


def build_router(agent: Agent) -> Router:
    r = Router()

    @r.get("/health")
    def health(_: dict[str, Any], __: dict[str, str]) -> tuple[int, Any]:
        checks = {"database": agent.db.ping(), "policy_sections": len(agent.index.sections)}
        for name, url in (("gateway", agent.s.gateway_url), ("delay_service", agent.s.delay_url)):
            try:
                call("GET", f"{url}/health", timeout=5)
                checks[name] = True
            except RuntimeError:
                checks[name] = False
        ok = all(checks.values())
        return (200 if ok else 503), {"status": "ok" if ok else "degraded", **checks}

    @r.post("/chat")
    def chat(body: dict[str, Any], _: dict[str, str]) -> tuple[int, Any]:
        return 200, agent.chat(body)

    @r.get("/claims")
    def claims(_: dict[str, Any], __: dict[str, str]) -> tuple[int, Any]:
        return 200, {"claims": agent.db.select("claims", {"status": "pending_review"})}

    @r.post("/claims/{claim_id}/decision")
    def decide(body: dict[str, Any], params: dict[str, str]) -> tuple[int, Any]:
        decision, reviewer = body.get("decision"), str(body.get("reviewer", "")).strip()
        if decision not in ("approved", "rejected") or not reviewer:
            return 400, {"error": "send decision (approved or rejected) and the reviewer's name"}
        if not agent.db.update_claim(int(params["claim_id"]), decision, reviewer):
            return 409, {"error": "no pending claim with that id"}
        log("claim_decided", claim=int(params["claim_id"]), decision=decision)
        return 200, {"claim": int(params["claim_id"]), "status": decision, "reviewer": reviewer}

    return r


def main() -> None:
    serve(build_router(Agent(settings())), int(os.getenv("PORT", "8080")), "virtual-agent")


if __name__ == "__main__":
    main()
