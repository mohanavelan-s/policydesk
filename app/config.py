"""Twelve-factor configuration loaded from environment variables with fail-early checks."""

import os
import secrets
from collections.abc import Mapping
from dataclasses import dataclass

DEV_ONLY_SECRET = "dev-only-secret-change-me-before-production"
MIN_PROD_SECRET_LEN = 32
LLM_PROVIDERS = {"offline", "gemini", "openai"}
EMBEDDING_PROVIDERS = {"offline", "gemini"}


@dataclass(frozen=True)
class Settings:
    env: str = "dev"
    secret_key: str = DEV_ONLY_SECRET
    database_path: str = "var/policydesk.db"
    llm_provider: str = "offline"
    llm_api_key: str = ""
    llm_model: str = "gemini-3.5-flash-lite"
    llm_api_url: str = ""
    embedding_provider: str = "offline"
    embedding_model: str = "gemini-embedding-2"
    price_input_per_million: float = 0.3
    price_output_per_million: float = 2.5
    monthly_token_budget: int = 2000000
    rate_limit_per_minute: int = 30
    login_limit_per_minute: int = 10
    session_minutes: int = 30
    max_question_chars: int = 500
    max_body_bytes: int = 64000
    cache_ttl_seconds: int = 300
    metrics_token: str = ""
    offline_delay_ms: int = 0

    @property
    def is_prod(self) -> bool:
        return self.env.lower() in {"prod", "production"}


def _get(source: Mapping[str, str], key: str, default: str) -> str:
    raw = source.get(key)
    return default if raw is None or raw.strip() == "" else raw.strip()


def _get_int(source: Mapping[str, str], key: str, default: int) -> int:
    raw = source.get(key)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError as error:
        raise RuntimeError(f"{key} must be an integer.") from error


def _get_float(source: Mapping[str, str], key: str, default: float) -> float:
    raw = source.get(key)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError as error:
        raise RuntimeError(f"{key} must be a number.") from error


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Load settings from env and validate secrets and provider keys at startup."""
    source = os.environ if env is None else env
    app_env = _get(source, "APP_ENV", "dev").lower()
    raw_secret = (source.get("SECRET_KEY") or "").strip()
    is_prod = app_env in {"prod", "production"}

    if is_prod:
        if (
            not raw_secret
            or raw_secret == DEV_ONLY_SECRET
            or len(raw_secret) < MIN_PROD_SECRET_LEN
        ):
            raise RuntimeError(
                "SECRET_KEY must be set to at least 32 random characters in production."
            )
        secret_key = raw_secret
    else:
        secret_key = raw_secret or secrets.token_urlsafe(32)

    llm_provider = _get(source, "LLM_PROVIDER", "offline").lower()
    embedding_provider = _get(source, "EMBEDDING_PROVIDER", "offline").lower()
    llm_api_key = _get(source, "LLM_API_KEY", "")
    llm_api_url = _get(source, "LLM_API_URL", "")

    if llm_provider not in LLM_PROVIDERS:
        raise RuntimeError(f"Unknown LLM_PROVIDER: {llm_provider}")
    if embedding_provider not in EMBEDDING_PROVIDERS:
        raise RuntimeError(f"Unknown EMBEDDING_PROVIDER: {embedding_provider}")
    if (llm_provider != "offline" or embedding_provider != "offline") and not llm_api_key:
        raise RuntimeError(
            "LLM_API_KEY must be set when using a real model or embedding provider."
        )
    if llm_provider == "openai" and not llm_api_url:
        raise RuntimeError("LLM_API_URL must be set when LLM_PROVIDER is openai.")

    return Settings(
        env=app_env,
        secret_key=secret_key,
        database_path=_get(source, "DATABASE_PATH", "var/policydesk.db"),
        llm_provider=llm_provider,
        llm_api_key=llm_api_key,
        llm_model=_get(source, "LLM_MODEL", "gemini-3.5-flash-lite"),
        llm_api_url=llm_api_url,
        embedding_provider=embedding_provider,
        embedding_model=_get(source, "EMBEDDING_MODEL", "gemini-embedding-2"),
        price_input_per_million=_get_float(source, "PRICE_INPUT_PER_MILLION", 0.3),
        price_output_per_million=_get_float(source, "PRICE_OUTPUT_PER_MILLION", 2.5),
        monthly_token_budget=_get_int(source, "MONTHLY_TOKEN_BUDGET", 2000000),
        rate_limit_per_minute=_get_int(source, "RATE_LIMIT_PER_MINUTE", 30),
        login_limit_per_minute=_get_int(source, "LOGIN_LIMIT_PER_MINUTE", 10),
        session_minutes=_get_int(source, "SESSION_MINUTES", 30),
        max_question_chars=_get_int(source, "MAX_QUESTION_CHARS", 500),
        max_body_bytes=_get_int(source, "MAX_BODY_BYTES", 64000),
        cache_ttl_seconds=_get_int(source, "CACHE_TTL_SECONDS", 300),
        metrics_token=_get(source, "METRICS_TOKEN", ""),
        offline_delay_ms=_get_int(source, "OFFLINE_DELAY_MS", 0),
    )
