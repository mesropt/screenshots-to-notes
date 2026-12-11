# /// script
# requires-python = ">=3.9"
# ///
"""Sum the tokens Claude Code spent since a moment and estimate their price.

    uv run usage.py --mark                                  # prints {"since": ..., "transcript": ...}
    uv run usage.py --since <time> [--also <transcript>]    # tokens and price since then
    # or: python3 usage.py ...

Reads the newest session transcript in ~/.claude/projects (the running session), the one given
with --also (the session of `start`, if `stop` runs in another one) and the subagent transcripts
next to them. Prices are Anthropic API list prices per 1M tokens (cached
2026-10-06); on a Claude subscription nothing is billed per token, the price is the API
equivalent.
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

# input, output, cache read per 1M tokens. Cache writes: 1.25x input (5 min), 2x input (1 h)
# (standard Anthropic multipliers; not in the cached table).
PRICES = {
    "claude-fable-5-1": (10.00, 50.00, 0.25),
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 0.20),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
}


def find_current_transcript() -> Path:
    projects = Path.home() / ".claude" / "projects"
    return max(projects.glob("*/*.jsonl"), key=lambda p: p.stat().st_mtime)


def find_transcripts_with_subagents(main_transcripts: set) -> list:
    return [path for main in main_transcripts for path in [main, *main.with_suffix("").glob("**/*.jsonl")]]


def load_usage_by_message(paths: list, since: datetime) -> dict:
    # One API response can be logged as several lines (one per content block) with the same
    # message id and usage, so count each id once.
    usage_by_id = {}
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            entry = json.loads(line)
            message = entry.get("message") or {}
            if entry.get("type") != "assistant" or "usage" not in message:
                continue
            if datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00")) < since:
                continue
            usage_by_id[message["id"]] = (message.get("model", "?"), message["usage"])
    return usage_by_id


def compute_cost_of_usage(model: str, usage: dict):
    if model not in PRICES:
        return None
    price_in, price_out, price_cache_read = PRICES[model]
    cache = usage.get("cache_creation") or {}
    write_5m = cache.get("ephemeral_5m_input_tokens", usage.get("cache_creation_input_tokens", 0))
    write_1h = cache.get("ephemeral_1h_input_tokens", 0)
    return (usage.get("input_tokens", 0) * price_in + usage.get("output_tokens", 0) * price_out
            + usage.get("cache_read_input_tokens", 0) * price_cache_read
            + write_5m * price_in * 1.25 + write_1h * price_in * 2) / 1_000_000


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mark", action="store_true")
    parser.add_argument("--since")
    parser.add_argument("--also", type=Path)
    args = parser.parse_args()
    if args.mark:
        print(json.dumps({"since": datetime.now(timezone.utc).isoformat(),
                          "transcript": str(find_current_transcript())}))
        return
    since = datetime.fromisoformat(args.since)
    main_transcripts = {find_current_transcript().resolve()}
    if args.also and args.also.exists():
        main_transcripts.add(args.also.resolve())
    totals = {"input": 0, "cache write": 0, "cache read": 0, "output": 0}
    cost, unpriced = 0.0, set()
    transcripts = find_transcripts_with_subagents(main_transcripts)
    for model, usage in load_usage_by_message(transcripts, since).values():
        totals["input"] += usage.get("input_tokens", 0)
        totals["cache write"] += usage.get("cache_creation_input_tokens", 0)
        totals["cache read"] += usage.get("cache_read_input_tokens", 0)
        totals["output"] += usage.get("output_tokens", 0)
        message_cost = compute_cost_of_usage(model, usage)
        if message_cost is None:
            unpriced.add(model)
        else:
            cost += message_cost
    print(", ".join(f"{name}: {count:,}" for name, count in totals.items()))
    print(f"total: {sum(totals.values()):,} tokens, about ${cost:.2f} at API list prices")
    if unpriced:
        print(f"no price for: {', '.join(sorted(unpriced))}")


if __name__ == "__main__":
    main()
