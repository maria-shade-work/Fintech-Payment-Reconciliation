# FinTech Payment Reconciliation & Risk Analytics

Payment and settlement NDJSON → validated event ledger → reconciliation and daily risk marts → CSV exports.

A compact, AI-assisted portfolio prototype using fictional data. No paid services or third-party dependencies. The public reference is for further learning, not the source of these files: https://github.com/rhythmbhavsar/banking-fraud-detection-platform.

## Quick start
Python 3.10+ (SQLite with window functions).
```sh
python pipeline.py
python -m unittest discover -s tests -v
```
Inspect `exports/*.csv` and `warehouse.db` using SQLite. One intentionally invalid sample record demonstrates quarantine. Repeat the command to verify batch idempotency. Use `--source path.ndjson --db warehouse.db --exports exports` for additional input batches.

## Architecture
Payment and settlement NDJSON → validated event ledger → reconciliation and daily risk marts → CSV exports.

## Reliability
- SHA-256 batch ledger and transactional row-level savepoints.
- Invalid records preserved in quarantine, conflicting IDs rejected.
- SQL views recomputed on query; CSV snapshots exported after commit.
- GitHub Actions runs the test suite on push and pull request.

## Scope and tradeoffs
High-value flags are illustrative rules, not a fraud classifier. Multiple settlements are summed; reversals and chargebacks are outside this prototype.
Accepted counts include identical duplicate rows. Source batches are small enough to fit memory; this is not a distributed or production system. Quarantine may contain raw input: do not use real confidential data. For production, add access controls, orchestration, observability, retention policies and volume testing. Review and adapt before publishing.
