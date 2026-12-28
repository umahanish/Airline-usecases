"""The LLM gateway: the one entry point for every GenAI use case on the platform.

What it does on every call, in order:
  1. checks the calling team and its daily token budget (429 when it is spent)
  2. redacts personal data (e-mail, phone, card and passport numbers) before text leaves the boundary
  3. screens the input for prompt injection
  4. routes by tier: "small" for classification, "large" for answers
  5. answers from its cache when the same request came before
  6. calls the provider: fake (offline), ollama (local), or Claude on bedrock, vertex or foundry
  7. screens the output (no card numbers), counts tokens, logs one line with no raw text

HTTP on port 8083:
  GET  /health
  POST /v1/complete  {"team", "tier": "small"|"large", "system", "prompt", "max_tokens"}
  GET  /v1/usage/{team}

Run:  python -m airline_ai.gateway
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import re
import time
from typing import Any, Callable

from .config import Settings, settings
from .store import redis_client
from .web import Router, call, log, serve

PROVIDERS = ("fake", "ollama", "bedrock", "vertex", "foundry")
TEAMS = {"customer-support", "operations", "finance", "data-office"}  # teams with a budget here

# --- personal data ---------------------------------------------------------------------------
EMAIL = re.compile(r"[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,8}")
CARD = re.compile(r"\d[\d -]{11,22}\d")  # a run of digits, spaces and dashes; checked below
WORD = re.compile(r"[a-z]+")  # words, for the offline classifier
PHONE = re.compile(r"\+?\d[\d ()-]{7,16}\d")
PASSPORT = re.compile(r"\b[A-Z]{1,2}\d{6,8}\b")
INJECTION = re.compile(
    r"ignore (all |any )?(previous|prior|above) (instructions|rules)|system prompt|you are now|developer mode",
    re.IGNORECASE,
)


def luhn_ok(digits: str) -> bool:
    nums = [int(c) for c in digits][::-1]
    total = sum(n if i % 2 == 0 else (n * 2 - 9 if n * 2 > 9 else n * 2) for i, n in enumerate(nums))
    return total % 10 == 0


def is_card(candidate: str) -> bool:
    digits = "".join(c for c in candidate if c.isdigit())
    return 13 <= len(digits) <= 19 and luhn_ok(digits)


def redact(text: str) -> tuple[str, dict[str, int]]:
    counts = {"email": 0, "card": 0, "phone": 0, "passport": 0}

    def sub(kind: str, pattern: re.Pattern[str], check: Callable[[str], bool] = lambda _: True) -> None:
        nonlocal text

        def repl(m: re.Match[str]) -> str:
            if not check(m.group(0)):
                return m.group(0)
            counts[kind] += 1
            return f"[{kind.upper()}]"

        text = pattern.sub(repl, text)

    sub("email", EMAIL)
    sub("card", CARD, is_card)  # only 13 to 19 digits that pass the card checksum
    sub("phone", PHONE)
    sub("passport", PASSPORT)
    return text, counts


def tokens(text: str) -> int:
    return max(1, len(text) // 4)  # rough count; the providers return the real one where they can


# --- providers -------------------------------------------------------------------------------
def fake_complete(system: str, prompt: str) -> str:
    """An offline stand-in that follows the platform's prompt conventions, so every path runs with no model.

    TASK=classify lists LABELS: pick the label whose keywords appear in the prompt.
    TASK=summarise: the first sentence of the prompt, shortened.
    TASK=answer gives CONTEXT blocks: answer with the first sentences of the best block and cite it.
    """
    if "TASK=summarise" in system:
        first = re.split(r"(?<=[.!?])\s+", " ".join(prompt.split()))[0]
        return first[:160]
    if "TASK=classify" in system:
        labels = re.findall(r"^- (\w+): (.*)$", system, re.MULTILINE)
        words = set(WORD.findall(prompt.lower()))
        best = max(labels, key=lambda kv: len(words & set(WORD.findall(kv[1].lower()))), default=("other", ""))
        return best[0] if words & set(WORD.findall(best[1].lower())) else labels[-1][0]
    blocks = prompt.split("[doc:")[1:]
    if blocks:
        doc, _, body = blocks[0].partition("]\n")
        body = body.split("\n\nQUESTION:")[0]
        sentences = re.split(r"(?<=[.!?])\s+", " ".join(body.split()))
        return " ".join(sentences[:2]) + f" [doc:{doc}]"
    return "I can help with flight status, rebooking, claims and our policies."


class Provider:
    def __init__(self, s: Settings, sdk: Any = None) -> None:
        if s.llm_provider not in PROVIDERS:
            raise ValueError(f"LLM_PROVIDER must be one of {PROVIDERS}, not {s.llm_provider!r}")
        self.s = s
        self.sdk = sdk
        self.clients: dict[str, Any] = {}

    def claude_client(self, model: str) -> Any:
        """The Claude client for the cloud platform. Pods sign in with workload identity: no API keys."""
        if model in self.clients:
            return self.clients[model]
        lib = self.sdk or importlib.import_module("anthropic")
        p = self.s.llm_provider
        if p == "bedrock":
            # Newer models (Opus 5.6, Sonnet 5.6) are on the bedrock-runtime endpoint with a geography
            # prefix such as global. ; others are on the Messages-API (Mantle) endpoint. Residency: a
            # global. id can run outside your region (infrastructure/residency.md).
            if model.split(".")[0] in {"global", "us", "eu", "apac", "jp", "au"}:
                client = lib.AnthropicBedrock(aws_region=self.s.aws_region or None)
            else:
                client = lib.AnthropicBedrockMantle(aws_region=self.s.aws_region or None)
        elif p == "vertex":
            client = lib.AnthropicVertex(project_id=self.s.vertex_project_id, region=self.s.vertex_region)
        else:  # foundry
            if self.s.foundry_auth == "entra":
                from azure.identity import DefaultAzureCredential, get_bearer_token_provider

                provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
                client = lib.AnthropicFoundry(azure_ad_token_provider=provider)
            else:
                client = lib.AnthropicFoundry()  # ANTHROPIC_FOUNDRY_RESOURCE and _API_KEY from the vault
        self.clients[model] = client
        return client

    def complete(self, model: str, system: str, prompt: str, max_tokens: int, tier: str) -> dict[str, Any]:
        p = self.s.llm_provider
        if p == "fake":
            text = fake_complete(system, prompt)
            return {"text": text, "tokens_in": tokens(system + prompt), "tokens_out": tokens(text), "stop": "end_turn"}
        if p == "ollama":
            body = {
                "model": model,
                "stream": False,
                "options": {"temperature": 0, "num_predict": max_tokens},
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            }
            out = call("POST", f"{self.s.ollama_url}/api/chat", body, timeout=self.s.llm_timeout_s)
            text = out["message"]["content"].strip()
            return {
                "text": text,
                "tokens_in": int(out.get("prompt_eval_count") or tokens(system + prompt)),
                "tokens_out": int(out.get("eval_count") or tokens(text)),
                "stop": "end_turn",
            }
        resp = self.claude_client(model).messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
            # Low effort for routing and labels, medium for answers: the per-route cost lever.
            output_config={"effort": "low" if tier == "small" else "medium"},
        )
        if resp.stop_reason == "refusal":
            return {"text": "", "tokens_in": resp.usage.input_tokens, "tokens_out": resp.usage.output_tokens, "stop": "refusal"}
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text").strip()
        return {"text": text, "tokens_in": resp.usage.input_tokens, "tokens_out": resp.usage.output_tokens, "stop": resp.stop_reason}

    def ready(self) -> dict[str, Any]:
        if self.s.llm_provider == "ollama":
            names = [m["name"] for m in call("GET", f"{self.s.ollama_url}/api/tags", timeout=5).get("models", [])]
            missing = [m for m in {self.s.small_model, self.s.large_model} if m not in names]
            return {"ok": not missing, "models": names, "missing": missing}
        return {"ok": True, "models": [self.s.small_model, self.s.large_model]}


class Gateway:
    def __init__(self, s: Settings, redis: Any = None, provider: Provider | None = None) -> None:
        self.s = s
        self.redis = redis if redis is not None else redis_client(s.redis_url)
        self.provider = provider or Provider(s)

    def usage_key(self, team: str) -> str:
        return f"budget:{team}:{time.strftime('%Y%m%d', time.gmtime())}"

    def complete(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        started = time.time()
        team, tier = str(body.get("team", "")), str(body.get("tier", "small"))
        if team not in TEAMS:
            return 403, {"error": f"unknown team {team!r}: every caller needs a team with a budget"}
        if tier not in ("small", "large"):
            return 400, {"error": "tier must be small or large"}
        max_tokens = min(int(body.get("max_tokens", 400)), 2000)
        used = int(self.redis.get(self.usage_key(team)) or 0)
        if used >= self.s.team_daily_tokens:
            return 429, {"error": f"team {team} has used its {self.s.team_daily_tokens} tokens for today"}

        system, r1 = redact(str(body.get("system", "")))
        prompt, r2 = redact(str(body.get("prompt", "")))
        redactions = {k: r1[k] + r2[k] for k in r1}
        if INJECTION.search(prompt):
            log("llm_blocked", team=team, reason="prompt_injection")
            return 200, {"text": "", "blocked": "prompt_injection", "redactions": redactions}

        model = self.s.small_model if tier == "small" else self.s.large_model
        key = "cache:" + hashlib.sha256(json.dumps([model, system, prompt, max_tokens]).encode()).hexdigest()
        cached = self.redis.get(key)
        if cached:
            out, hit = json.loads(cached), True
        else:
            out, hit = self.provider.complete(model, system, prompt, max_tokens, tier), False
            if out["stop"] != "refusal":
                self.redis.set(key, json.dumps(out), ex=3600)
        text, r3 = redact(out["text"])  # output screen: nothing card-shaped goes back to a customer
        spent = 0 if hit else out["tokens_in"] + out["tokens_out"]
        if spent:
            self.redis.incrby(self.usage_key(team), spent)
            self.redis.expire(self.usage_key(team), 2 * 86400)
        log("llm_call", team=team, tier=tier, model=model, provider=self.s.llm_provider, cached=hit,
            tokens_in=out["tokens_in"], tokens_out=out["tokens_out"], ms=round((time.time() - started) * 1000),
            redactions=sum(redactions.values()), output_redactions=sum(r3.values()), stop=out["stop"],
            prompt_sha=hashlib.sha256(prompt.encode()).hexdigest()[:12])
        return 200, {"text": text, "model": model, "cached": hit, "stop": out["stop"], "redactions": redactions,
                     "tokens": {"in": out["tokens_in"], "out": out["tokens_out"]}}


def build_router(gw: Gateway) -> Router:
    r = Router()

    @r.get("/health")
    def health(_: dict[str, Any], __: dict[str, str]) -> tuple[int, Any]:
        try:
            ready = gw.provider.ready()
        except RuntimeError as exc:
            ready = {"ok": False, "error": str(exc)}
        return (200 if ready["ok"] else 503), {"status": "ok" if ready["ok"] else "model not ready",
                                                "provider": gw.s.llm_provider, **ready}

    @r.post("/v1/complete")
    def complete(body: dict[str, Any], _: dict[str, str]) -> tuple[int, Any]:
        return gw.complete(body)

    @r.get("/v1/usage/{team}")
    def usage(_: dict[str, Any], params: dict[str, str]) -> tuple[int, Any]:
        used = int(gw.redis.get(gw.usage_key(params["team"])) or 0)
        return 200, {"team": params["team"], "tokens_today": used, "daily_limit": gw.s.team_daily_tokens}

    return r


def main() -> None:
    serve(build_router(Gateway(settings())), int(os.getenv("PORT", "8083")), "llm-gateway")


if __name__ == "__main__":
    main()
