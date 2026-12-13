# UK banking payment testing simulator

Synthetic FPS, CHAPS, Bacs Direct Credit and Direct Debit lifecycle, approval, returns, balanced journal, reconciliation and XML examples. All amounts in pence.

```sh
pip install -r requirements.txt
python -m pytest -n 2
uvicorn app:app
```
Open http://localhost:8000 for the interactive demo. PostgreSQL tests skip unless DATABASE_URL is set. For database execution: `docker compose run --rm tests`. For dashboard: `docker compose up --build app`.

[Architecture and limitations](docs/ARCHITECTURE.md) · [150 interview questions](docs/INTERVIEW.md). CI runs PostgreSQL tests, blocking dependency audit, coverage, JUnit and Allure raw reports. Not a certified scheme implementation or production banking system.
