# Fintech Feedback Collector API

**Individual Software Engineering Project**  
**Student:** [Your full name]  
**Group number:** Individual submission — confirm with instructor whether a group number is required.

## Overview
A small REST API for collecting customer feedback about fintech services. Customers can submit feedback about payments, cards, mobile banking, or other topics. An administrator can retrieve feedback using an API key.

## Technology
Python, Flask, SQLite, pytest, Docker, GitHub Actions.

## Project structure
```text
.
├── .github/workflows/ci.yml
├── docs/
│   ├── openapi.yaml
│   ├── security-notes.md
│   └── slo.md
├── src/app.py
├── tests/test_api.py
├── Dockerfile
├── requirements.txt
├── .dockerignore
├── .gitignore
├── CHANGELOG.md
└── README.md
```

## Requirements
Python 3.11+ and pip. Docker is optional for local development.

## Install and run locally
1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`.
3. Set an API key and database path (examples below).
4. Start the API: `python -m src.app`.

Linux/macOS:
```bash
export API_KEY="replace-with-a-long-random-key"
export DATABASE_PATH="feedback.db"
python -m src.app
```

Windows PowerShell:
```powershell
$env:API_KEY = "replace-with-a-long-random-key"
$env:DATABASE_PATH = "feedback.db"
python -m src.app
```

The API runs at `http://localhost:5000`.

## API usage
Submit feedback:
```bash
curl -X POST http://localhost:5000/v1/feedback \
  -H "Content-Type: application/json" \
  -d '{"category":"payments","rating":5,"message":"The transfer was easy to complete."}'
```

List feedback (administrator):
```bash
curl http://localhost:5000/v1/feedback -H "X-API-Key: YOUR_API_KEY"
```

Get one feedback item:
```bash
curl http://localhost:5000/v1/feedback/FEEDBACK_ID -H "X-API-Key: YOUR_API_KEY"
```

Health:
```bash
curl http://localhost:5000/v1/health
```

## Authentication credentials
Set `API_KEY` in the environment before starting the service. Use the same value in the `X-API-Key` request header for administrative GET endpoints. The default key is for local development only and must be replaced. Never commit real credentials.

## Test and quality checks
```bash
pip install -r requirements.txt
pytest --cov=src --cov-report=term-missing
ruff check .
pip-audit
```

## Docker
Build:
```bash
docker build -t fintech-feedback-collector:1.0.0 .
```
Run:
```bash
docker run --rm -p 5000:5000 \
  -e API_KEY="replace-with-a-long-random-key" \
  -e DATABASE_PATH="/data/feedback.db" \
  -v feedback-data:/data \
  fintech-feedback-collector:1.0.0
```

## Version control and individual-work note
The assignment describes a two-person group and pull-request collaboration. This submission is being developed by one student. Do not invent a second member or fabricated reviews. Use a separate feature branch and pull requests where practical; document the individual-work exception and ask the instructor how to record the group number and collaboration evidence. Release version: `1.0.0`.

## Documentation
See `docs/openapi.yaml`, `docs/security-notes.md`, `docs/slo.md`, and `CHANGELOG.md`.
