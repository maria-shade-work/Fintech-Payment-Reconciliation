# Data contract

One JSON object per line, UTC or offset-aware timestamps. Values and identifiers are synthetic.

## Example accepted records
```json
[
  {
    "id": "e1",
    "payment": "p1",
    "kind": "payment",
    "cents": 120000,
    "ts": "2026-01-01T09:00:00Z"
  },
  {
    "id": "e2",
    "payment": "p1",
    "kind": "settlement",
    "cents": 119000,
    "ts": "2026-01-02T09:00:00Z"
  }
]
```

## Marts
Payment and settlement NDJSON → validated event ledger → reconciliation and daily risk marts → CSV exports.

## Limits
High-value flags are illustrative rules, not a fraud classifier. Multiple settlements are summed; reversals and chargebacks are outside this prototype.
