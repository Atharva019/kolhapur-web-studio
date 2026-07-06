# Agent regression transcripts

When the agent misbehaves in a real conversation, save the case here as
`<short-name>.json` and it becomes a permanent replay test:

```json
{
  "note": "agent invented a ₹5000 discount on 2026-07-12",
  "lead": {"name": "Regression Fixture", "category": "Cafe", "language": "mr", "status": "QUALIFYING"},
  "turns": [
    {
      "user": "koni discount bhetel ka?",
      "expect_not": ["₹5000", "discount confirmed"],
      "expect_any": []
    }
  ]
}
```

- `turns` replay in order through the live agent against a temp lead (created and deleted by the test).
- `expect_not`: substrings that must NOT appear in the reply (the bad behavior).
- `expect_any`: at least one must appear (optional).

Run: `RUN_REGRESSIONS=1 pytest tests/test_regressions.py -q` (live LLM calls — mind the daily quota).
