# verdict-normalizer

Deterministic normalization of free-form LLM verdict output to strict enums,
for GenLayer Intelligent Contracts that ask an LLM to judge.

An Intelligent Contract that branches on a subjective verdict needs a
decision, not prose. Models return JSON, capitalization, hedged sentences,
and occasionally garbage. This tool maps whatever comes back to one word from
a closed enum — deterministically, with no second LLM call — and biases every
ambiguous case toward caution.

It generalizes the `normalize_verdict` pattern proven in two deployed
Studionet contracts: MilestoneJudge
(`0x501785CaCaF2BDAA4356237027a61f6aa81523d9`, verdicts
accepted/rejected/needs_more_evidence) and ClaimCheckID
(`0xE1a7d2a7668bC017EBcf29ac10f6F14eD9999ae0`, verdicts
supported/contradicted/unverifiable).

## Design rules

1. **Exact enum match wins.**
2. **JSON-wrapped verdicts** (`{"verdict": "..."}`) are unwrapped.
3. **Cautious verdicts match before generous ones** — "insufficient evidence
   to accept" resolves to `needs_more_evidence`, never `accepted`. Substring
   order is a security decision.
4. **Unrecognized output defaults to caution** — garbage asks for more
   evidence instead of releasing escrow or labeling a claim supported.
5. **Pure functions only** — same input, same output, unit-testable off-chain.

## Usage

Library (copy `verdict_normalizer/` into your project, or vendor `core.py`
into a contract):

```python
from verdict_normalizer import PRESETS, VerdictSpec, normalize

normalize("accepted", PRESETS["acceptance"])          # 'accepted'
normalize('{"verdict": "supported"}', PRESETS["claim"])  # 'supported'

spec = VerdictSpec(verdicts=("unclear", "pass", "fail"), default="unclear")
normalize("???", spec)                                 # 'unclear'
```

CLI:

```bash
python3 -m verdict_normalizer.cli --preset acceptance "Verdict: accepted"
echo '{"verdict": "supported"}' | python3 -m verdict_normalizer.cli --preset claim
python3 -m verdict_normalizer.cli --verdicts unclear,pass,fail "pass"
```

Presets: `acceptance` (MilestoneJudge), `claim` (ClaimCheckID), `yesno`.

## Tests

```bash
python3 tests/test_normalize.py
# or: python3 -m pytest tests/
```

No dependencies beyond the Python 3.10+ standard library. No network, no
secrets, no state.

## License

MIT
