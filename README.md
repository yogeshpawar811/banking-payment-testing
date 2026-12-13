# UK banking payment testing simulator

Synthetic FPS, CHAPS, Bacs Direct Credit and Direct Debit lifecycle, approval, returns, balanced journal, reconciliation and XML examples. All amounts in pence.

```sh
pip install -r requirements.txt
python -m pytest -n 2
uvicorn app:app
```
Open http://localhost:8000 for the interactive demo. PostgreSQL tests skip unless DATABASE_URL is set. For database execution: `docker compose run --rm tests`. For dashboard: `docker compose up --build app`.

[Architecture and limitations](docs/ARCHITECTURE.md) · [150 interview questions](docs/INTERVIEW.md). CI runs PostgreSQL tests, blocking dependency audit, coverage, JUnit and Allure raw reports. Not a certified scheme implementation or production banking system.

## Durable operations extension
Set DATABASE_URL, JWT_SECRET (at least 32 random bytes), MAKER_PASSWORD and CHECKER_PASSWORD (distinct random values). For Compose export the three secret variables before running any service. Open /dashboard, sign in as maker to initiate, then checker to approve, settle and inspect state. All users share a fictional dashboard instance. Do not expose it publicly. The PostgreSQL JSONB state is transactional, but only the internal two-account workflow uses it; FPS/CHAPS/Bacs remain the original in-memory simulator. Mandate versioning is standalone and does not enforce collection limits in the durable transfer path. XML validation is a strict custom envelope, not official ISO XSD. Timeout recovery simulates a lost response after commit, not external clearing uncertainty. Docker and browser execution require separate verification.
