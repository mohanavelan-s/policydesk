"""Capacity, latency concurrency, and unit-economics estimates (pure math, no I/O)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Load:
    users: int = 10000
    daily_active_share: float = 0.2
    questions_per_active_user: float = 5
    peak_hour_share: float = 0.15
    burst_factor: float = 5
    input_tokens: int = 3000
    output_tokens: int = 500
    model_seconds: float = 2.0
    cache_hit_share: float = 0.0
    price_input_per_million: float = 0.3
    price_output_per_million: float = 2.5


def estimate(load: Load) -> dict[str, float]:
    """Compute daily traffic, concurrent model calls, token volume, and model spend."""
    # Total daily questions = total users * active fraction * questions per active user.
    questions = load.users * load.daily_active_share * load.questions_per_active_user
    # Average RPS spreads daily volume uniformly over 86,400 seconds (24 hours).
    average = questions / 86_400
    # Peak RPS concentrates the peak hour's share of questions into 3,600 seconds.
    peak = questions * load.peak_hour_share / 3600
    # Burst RPS scales peak-hour rate by the short-lived spike factor.
    burst = peak * load.burst_factor
    # Only cache misses invoke the language model.
    miss_share = 1 - load.cache_hit_share
    calls = questions * miss_share
    # Little's law: concurrent calls in flight = uncached arrival rate * model latency.
    in_flight = burst * miss_share * load.model_seconds
    input_tokens = calls * load.input_tokens
    output_tokens = calls * load.output_tokens
    # Daily token spend sums input and output token charges priced per 1,000,000 tokens.
    cost_day = (
        input_tokens * load.price_input_per_million
        + output_tokens * load.price_output_per_million
    ) / 1_000_000
    return {
        "questions_per_day": questions,
        "average_per_second": average,
        "peak_per_second": peak,
        "burst_per_second": burst,
        "model_calls_in_flight": in_flight,
        "input_tokens_per_day": input_tokens,
        "output_tokens_per_day": output_tokens,
        "model_cost_per_day": cost_day,
        # Monthly spend approximates a 30-day billing month.
        "model_cost_per_month": cost_day * 30,
    }


def price_per_user(
    model_month: float, fixed_month: float, users: int, gross_margin: float
) -> dict[str, float]:
    """Return monthly cost and target subscription price per user for a gross margin."""
    if users <= 0:
        raise ValueError("users must be positive")
    if not 0 <= gross_margin < 1:
        raise ValueError("gross_margin must be between 0 and 1")
    # Cost per user splits variable model spend plus fixed infrastructure across all users.
    cost = (model_month + fixed_month) / users
    # Price per user solves (price - cost) / price = gross_margin.
    price = cost / (1 - gross_margin)
    return {"cost_per_user": cost, "price_per_user": price}
