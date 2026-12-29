"""Core normalization logic. Pure functions, no I/O, no network.

Design rules (from MilestoneJudge / ClaimCheckID on GenLayer Studionet):
1. Exact enum match wins.
2. JSON-wrapped verdicts ({"verdict": "..."}) are unwrapped.
3. Cautious verdicts are matched before generous ones, so hedged output
   like "insufficient evidence to accept" never resolves to "accepted".
4. Anything unrecognized defaults to the cautious verdict, never the
   favorable one. Garbage in -> ask for more evidence, not release funds.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class VerdictSpec:
    """A strict verdict enum plus ordered keyword rules.

    rules: tuple of (verdict, keywords) checked in order; put cautious
    verdicts first. default: verdict for unrecognized output.
    """

    verdicts: tuple[str, ...]
    rules: tuple[tuple[str, tuple[str, ...]], ...] = field(default_factory=tuple)
    default: str = ""

    def __post_init__(self) -> None:
        if not self.verdicts:
            raise ValueError("verdicts must not be empty")
        default = self.default or self.verdicts[-1]
        if default not in self.verdicts:
            raise ValueError(f"default {default!r} not in verdicts")
        object.__setattr__(self, "default", default)
        for verdict, _ in self.rules:
            if verdict not in self.verdicts:
                raise ValueError(f"rule verdict {verdict!r} not in verdicts")


def _unwrap(raw: str) -> str:
    text = (raw or "").strip().lower()
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            text = str(parsed.get("verdict", "")).strip().lower()
    except Exception:
        pass
    return text


def normalize(raw: str, spec: VerdictSpec) -> str:
    """Map free-form LLM output to one of spec.verdicts (deterministic)."""
    text = _unwrap(raw)
    for verdict in spec.verdicts:
        if text == verdict:
            return verdict
    for verdict, keywords in spec.rules:
        if any(keyword in text for keyword in keywords):
            return verdict
    # Fall back to substring match on the enum names themselves,
    # in spec order (declare cautious verdicts first).
    for verdict in spec.verdicts:
        if verdict in text:
            return verdict
    return spec.default


PRESETS: dict[str, VerdictSpec] = {
    # MilestoneJudge: subjective acceptance adjudication.
    "acceptance": VerdictSpec(
        verdicts=("needs_more_evidence", "accepted", "rejected"),
        rules=(
            ("needs_more_evidence", ("needs_more", "more evidence", "insufficient")),
            ("accepted", ("accept",)),
            ("rejected", ("reject",)),
        ),
        default="needs_more_evidence",
    ),
    # ClaimCheckID: public-claim verification against a source.
    "claim": VerdictSpec(
        verdicts=("unverifiable", "supported", "contradicted"),
        rules=(
            ("unverifiable", ("unverifiable", "insufficient", "cannot verify")),
            ("contradicted", ("contradict", "false", "hoax")),
            ("supported", ("support", "true")),
        ),
        default="unverifiable",
    ),
    # Generic yes/no with a cautious third option.
    "yesno": VerdictSpec(
        verdicts=("unclear", "yes", "no"),
        rules=(
            ("unclear", ("unclear", "insufficient", "cannot determine")),
            ("no", ("no", "false", "negative")),
            ("yes", ("yes", "true", "affirmative")),
        ),
        default="unclear",
    ),
}
