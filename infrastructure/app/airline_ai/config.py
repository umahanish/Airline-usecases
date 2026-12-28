"""Settings, read once from environment variables. The same names are used in Compose and Kubernetes."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


@dataclass(frozen=True)
class Settings:
    # Where the lake and the model registry live (a volume locally, a bucket mount or sync in the cloud).
    data_dir: str = field(default_factory=lambda: _env("DATA_DIR", "./data"))
    # Redis: the event stream and the online feature store.
    redis_url: str = field(default_factory=lambda: _env("REDIS_URL", ""))
    # PostgreSQL: claims, approvals, no-show forecasts and the audit log.
    database_url: str = field(default_factory=lambda: _env("DATABASE_URL", ""))
    # Service addresses, by name (Compose and Kubernetes give the same names).
    delay_url: str = field(default_factory=lambda: _env("DELAY_URL", "http://delay-service:8081"))
    optimiser_url: str = field(default_factory=lambda: _env("OPTIMISER_URL", "http://recovery-optimiser:8082"))
    gateway_url: str = field(default_factory=lambda: _env("GATEWAY_URL", "http://llm-gateway:8083"))
    # LLM gateway: which provider, which models, and the limits per team.
    llm_provider: str = field(default_factory=lambda: _env("LLM_PROVIDER", "fake"))
    ollama_url: str = field(default_factory=lambda: _env("OLLAMA_URL", "http://ollama:11434"))
    small_model: str = field(default_factory=lambda: _env("SMALL_MODEL", "llama3.2:3b"))
    large_model: str = field(default_factory=lambda: _env("LARGE_MODEL", "llama3.2:3b"))
    team_daily_tokens: int = field(default_factory=lambda: int(_env("TEAM_DAILY_TOKENS", "200000")))
    aws_region: str = field(default_factory=lambda: _env("AWS_REGION", ""))
    vertex_project_id: str = field(default_factory=lambda: _env("VERTEX_PROJECT_ID", ""))
    vertex_region: str = field(default_factory=lambda: _env("VERTEX_REGION", "global"))
    foundry_auth: str = field(default_factory=lambda: _env("FOUNDRY_AUTH", "entra"))
    # How long a model answer may take before the gateway gives up (a laptop model is slow the first time).
    llm_timeout_s: float = field(default_factory=lambda: float(_env("LLM_TIMEOUT_S", "120")))

    @property
    def lake_dir(self) -> str:
        return os.path.join(self.data_dir, "lake")

    @property
    def models_dir(self) -> str:
        return os.path.join(self.data_dir, "models")


def settings() -> Settings:
    return Settings()


NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")  # scenario and dataset names: no slashes, no dots


def lake_path(lake_dir: str, folder: str, name: str) -> str:
    """lake_dir/folder/name.csv, after checking that the result cannot leave the lake.

    Scenario names come from the command line, so they are checked before they become a path.
    """
    if not NAME.match(folder) or not NAME.match(name):
        raise ValueError(f"not a valid lake name: {folder}/{name}")
    base = os.path.realpath(lake_dir)
    path = os.path.realpath(os.path.join(base, folder, f"{name}.csv"))
    if os.path.commonpath([base, path]) != base:
        raise ValueError("path leaves the lake")
    return path
