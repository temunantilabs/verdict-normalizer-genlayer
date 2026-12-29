import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from verdict_normalizer import PRESETS, VerdictSpec, normalize

ACC = PRESETS["acceptance"]
CLAIM = PRESETS["claim"]


def test_exact():
    assert normalize("accepted", ACC) == "accepted"
    assert normalize("REJECTED", ACC) == "rejected"
    assert normalize("supported", CLAIM) == "supported"


def test_json_wrapped():
    assert normalize('{"verdict": "accepted"}', ACC) == "accepted"
    assert normalize('{"verdict": "Contradicted"}', CLAIM) == "contradicted"


def test_hedged_caution_wins():
    # Cautious verdict checked before generous: never release on a hedge.
    assert normalize("insufficient evidence to accept", ACC) == "needs_more_evidence"
    assert normalize("cannot verify, might be true", CLAIM) == "unverifiable"


def test_garbage_defaults_to_caution():
    assert normalize("", ACC) == "needs_more_evidence"
    assert normalize("the weather is nice", CLAIM) == "unverifiable"
    assert normalize(None, ACC) == "needs_more_evidence"


def test_sentence_output():
    assert normalize("Verdict: accepted, all criteria met.", ACC) == "accepted"
    assert normalize("This is a hoax.", CLAIM) == "contradicted"


def test_custom_spec():
    spec = VerdictSpec(verdicts=("unclear", "pass", "fail"), default="unclear")
    assert normalize("pass", spec) == "pass"
    assert normalize("???", spec) == "unclear"


def test_invalid_spec_rejected():
    try:
        VerdictSpec(verdicts=("a",), default="b")
    except ValueError:
        return
    raise AssertionError("expected ValueError")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok {name}")
    print("all tests passed")
