# Coffee Rating Application

A beginner-friendly Flask app where users vote for their favourite coffee. Votes are stored permanently in SQLite, the list is sorted by votes, and the current leader is highlighted.

## Requirements
- Python 3.9+
- Flask (see `requirements.txt`)

## Setup (Windows, VS Code terminal)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
If activation is blocked, run once: `Set-ExecutionPolicy -Scope Process Bypass`

## Run
```powershell
python app.py
```
Open http://127.0.0.1:5000. The database (`database/coffee.db`) is created and seeded with 6 coffees automatically on first run; restarting never duplicates data or resets votes.

## API
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/items` | All coffees as JSON, sorted by votes (highest first) |
| POST | `/items/<id>/vote` | Adds one vote using `UPDATE items SET votes = votes + 1 WHERE id = ?`; returns the updated item |

Example: `POST /items/1/vote` returns `{"id": 1, "name": "Espresso", "votes": 1}`.
Unknown id returns HTTP 404: `{"error": "Coffee with id 999 not found"}`.

## Testing
Automated tests (home page, seeding, no duplicate seeds, vote +1, 404, sorting, persistence, concurrent votes):
```powershell
python -m unittest discover -v tests
```
Manual checks:
1. Open the app, click Vote several times quickly; the counts update from the server's response.
2. Stop the server (Ctrl+C) and run `python app.py` again; votes are still there.
3. Visit http://127.0.0.1:5000/items to see the raw JSON.
4. Test 404: `curl -X POST http://127.0.0.1:5000/items/999/vote`

## Security
- All SQL is parameterized (no string-built queries).
- Coffee names are rendered with `textContent`, so HTML in names cannot run.

## Project Structure
```
app.py  requirements.txt  README.md  .gitignore
database/   (SQLite file created at runtime)
templates/index.html
static/css/style.css   static/js/script.js
tests/test_app.py
screenshots/
```

## Screenshots
![Coffee Rating App](screenshots/app.png)
