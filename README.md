
# Smart Task Analyzer

This is a ready-to-run submission of **Smart Task Analyzer** — a small Django + DRF backend and a minimal static frontend (HTML/CSS/JS).
It analyzes tasks and returns prioritized suggestions using an explainable scoring algorithm (urgency, importance, effort, dependencies). This repo is structured for direct upload to GitHub or submission.

---

## What's included
- `backend/` — Django project (`task_analyzer`) and `tasks` app
- `frontend/` — HTML/CSS/JS UI that sends tasks to the backend
- `requirements.txt` — Python dependencies for backend
- `screenshots/` — placeholder images (optional)
- Unit tests for scoring and cycle detection

---

## Quick setup (local)
1. Create virtual environment
```bash
cd backend
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

2. Open frontend
- Open `frontend/index.html` in your browser (or serve it via a simple static server)
- UI will call `http://127.0.0.1:8000/api/tasks/analyze/` to analyze tasks

---

## API (brief)
### POST /api/tasks/analyze/
- Accepts JSON array of tasks or `{ "tasks": [ ... ] }`
- Query param `strategy` supports: `smart` (default), `fastest`, `deadline`
- Response: array of tasks with fields: `id`, `title`, `score`, `explanation`, `raw`, `cycle` (optional)

### GET /api/tasks/suggest/
- Accepts `tasks` URL param containing JSON array
- Returns top 3 tasks with `why` explanation

---

## Task input format (example)
```json
[
  {
    "id": 1,
    "title": "Fix login",
    "due_date": "2025-12-01",
    "importance": 8,
    "estimated_hours": 2,
    "dependencies": []
  }
]
```

---

## Scoring algorithm (detailed)

The algorithm computes a score in the 0–100 range by combining four components:

- **Urgency (weight: 0.40)**  
  - If overdue → urgency_score = 1.0 (maximum)  
  - Else map days-until-due to levels:
    - <=3 days → 0.95
    - <=7 days → 0.70
    - <=30 days → 0.40
    - >30 days or no date → 0.10 (or 0 when no date)
  - Contribution = urgency_score * 0.40 * 100

- **Importance (weight: 0.35)**  
  - Normalized importance = clamp(1..10)/10  
  - Contribution = normalized * 0.35 * 100

- **Effort (weight: 0.15)**  
  - Quick wins get higher effort score:
    - <=1h → 0.90
    - <=3h → 0.60
    - >3h → 0.20
  - Contribution = effort_score * 0.15 * 100

- **Dependencies (weight: 0.10)**  
  - Count how many tasks depend on this task (`_dependent_count`)
  - dep_score = min(1.0, dependent_count / 3.0)
  - Contribution = dep_score * 0.10 * 100

Total score = sum(contributions), rounded to 2 decimals.

**Overdue arithmetic example**  
Task with due in 2 days, importance=8, estimated_hours=3, dependent_count=1:
- Urgency: 0.95 * 0.4 * 100 = 38.0  
- Importance: 0.8 * 0.35 * 100 = 28.0  
- Effort: (3h -> 0.6) -> 0.6 * 0.15 * 100 = 9.0  
- Dependencies: (1 -> 0.333...) -> 0.333... * 0.10 * 100 = 3.33  
Total ≈ 78.33

---

## Tests
Run tests in `backend/`:
```bash
python manage.py test
```
Tests include:
- quick-win vs long task
- overdue scoring
- cycle detection

---

## Notes & assumptions
- `due_date` format: YYYY-MM-DD. Invalid dates are treated as no date.
- If `id` is missing, server assigns temporary sequential IDs.
- Circular dependencies are flagged in results (`cycle: true`) and explanation includes `circular dependency detected`.
- We prioritize explainability over machine-learned models to make grading easier.

---

If you want, I can also:
- Add Dockerfile / docker-compose
- Host it temporarily and provide a live link
- Add an Eisenhower matrix UI view

