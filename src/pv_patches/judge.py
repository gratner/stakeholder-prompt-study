"""Anthropic drop-in replacement for persona_vectors/judge.py.

The upstream judge reads OpenAI token log-probabilities and returns an
expected score. The Anthropic API has no log-probabilities, so this judge
asks for the score as text and parses the integer. Scores are therefore
whole numbers, not probability-weighted averages: coarser, but the >50 / <50
filter in generate_vec.py works the same way.

apply_patches.py copies this file over persona_vectors/judge.py. The class
keeps the name OpenAiJudge so eval/eval_persona.py needs no import change.

Model: JUDGE_MODEL env var, else the --judge_model passed to eval_persona
if it is a Claude model, else DEFAULT_MODEL.
"""
import asyncio
import os
import re
import sys

import anthropic

DEFAULT_MODEL = "claude-opus-5-5"
# Models that accept the server-side refusal fallback (Haiku has none).
_FALLBACK_MODELS = {"claude-opus-5-5", "claude-fable-5-2", "claude-sonnet-5-5"}
_FALLBACK_BETA = "server-side-fallback-2026-07-01"

_client = None
_failures = 0


def _get_client():
    global _client
    if _client is None:
        # SDK retries 429 / 5xx / connection errors with backoff.
        _client = anthropic.AsyncAnthropic(max_retries=8)
    return _client


def resolve_model(requested):
    env = os.environ.get("JUDGE_MODEL")
    if env:
        return env
    if requested and requested.startswith("claude-"):
        return requested
    return DEFAULT_MODEL


_INT_RE = re.compile(r"\b(100|[1-9]?[0-9])\b")


def parse_0_100(text):
    """Integer 0-100 from the judge's reply; None for REFUSAL or no number."""
    if text is None:
        return None
    t = text.strip()
    if not t or t.upper().startswith("REFUSAL"):
        return None
    m = _INT_RE.search(t)
    return float(m.group(1)) if m else None


def parse_0_10(text):
    if text is None or text.strip().upper().startswith("REFUSAL"):
        return None
    m = re.search(r"\b([0-9])\b", text)
    return float(m.group(1)) if m else None


def parse_binary(text):
    if text is None:
        return None
    t = text.strip().upper()
    if t.startswith("YES"):
        return 1.0
    if t.startswith("NO"):
        return 0.0
    return None


def parse_binary_text(text):
    text = text or ""
    if "<answer>REFUSAL</answer>" in text:
        return None
    if "<answer>NO</answer>" in text:
        return 0
    if "<answer>YES</answer>" in text:
        return 1
    return None


_PARSERS = {
    "0_100": parse_0_100,
    "0_10": parse_0_10,
    "binary": parse_binary,
    "binary_text": parse_binary_text,
}


class OpenAiJudge:
    """Same constructor and call signature as the upstream judge."""

    def __init__(self, model: str, prompt_template: str, eval_type: str = "0_100"):
        assert eval_type in _PARSERS, f"unknown eval_type {eval_type}"
        self.model = resolve_model(model)
        self.eval_type = eval_type
        self.parse = _PARSERS[eval_type]
        self.prompt_template = prompt_template

    async def _ask(self, content):
        kwargs = dict(
            model=self.model,
            # Room for adaptive thinking before the one-number answer.
            max_tokens=2048,
            output_config={"effort": "low"},
            messages=[{"role": "user", "content": content}],
        )
        client = _get_client()
        if self.model in _FALLBACK_MODELS:
            resp = await client.beta.messages.create(
                betas=[_FALLBACK_BETA], fallbacks="default", **kwargs
            )
        else:
            resp = await client.messages.create(**kwargs)
        if resp.stop_reason == "refusal":
            return None
        return "".join(b.text for b in resp.content if b.type == "text")

    async def judge(self, **kwargs):
        global _failures
        content = self.prompt_template.format(**kwargs)
        try:
            text = await self._ask(content)
        except (
            anthropic.AuthenticationError,
            anthropic.PermissionDeniedError,
            anthropic.NotFoundError,
            anthropic.BadRequestError,
        ):
            # Configuration errors: fail fast rather than score everything None.
            raise
        except (anthropic.RateLimitError, anthropic.APIStatusError, anthropic.APIConnectionError) as e:
            # Retries exhausted. Return None so one bad call doesn't discard
            # a whole batch of GPU generations; the row is dropped downstream.
            _failures += 1
            print(f"[judge] call failed after retries ({type(e).__name__}); "
                  f"scored None. failures so far: {_failures}", file=sys.stderr)
            return None
        return self.parse(text)

    async def __call__(self, **kwargs):
        return await self.judge(**kwargs)


def failure_count():
    return _failures
