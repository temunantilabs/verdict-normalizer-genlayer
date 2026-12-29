# Examples

Library:

```python
from verdict_normalizer import PRESETS, normalize

normalize("accepted", PRESETS["acceptance"])
# 'accepted'

normalize('{"verdict": "Rejected"}', PRESETS["acceptance"])
# 'rejected'

# Hedged output never resolves to the generous verdict:
normalize("insufficient evidence to accept", PRESETS["acceptance"])
# 'needs_more_evidence'

# Garbage defaults to caution:
normalize("the weather is nice", PRESETS["claim"])
# 'unverifiable'
```

CLI:

```bash
python3 -m verdict_normalizer.cli --preset acceptance "Verdict: accepted"
# accepted

echo '{"verdict": "supported"}' | python3 -m verdict_normalizer.cli --preset claim
# supported

python3 -m verdict_normalizer.cli --verdicts unclear,pass,fail "pass"
# pass
```

Custom enum in a contract: declare the cautious verdict first and use it as
the default, so unrecognized model output asks for more evidence instead of
granting the favorable outcome.
