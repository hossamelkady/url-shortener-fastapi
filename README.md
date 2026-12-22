# URL Shortener (Python + FastAPI)

Source code for the Solve & Ship video **"Build a URL Shortener with Python & FastAPI"**.

Watch the video on the Solve & Ship YouTube channel: https://www.youtube.com/@solveandship

A small API that turns long URLs into short codes, redirects visitors to the original page, counts clicks, and comes with automated tests.

## Requirements
- Python 3.10 or newer

## Run it
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```
The API runs at http://localhost:8000. Interactive docs: http://localhost:8000/docs

## Try it
```bash
# shorten a link
curl -X POST localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://docs.python.org/3/library/sqlite3.html"}'

# custom code
curl -X POST localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://fastapi.tiangolo.com", "custom_code": "fastapi"}'

# follow a short link (shows the 307 redirect)
curl -i localhost:8000/fastapi

# click stats
curl localhost:8000/stats/fastapi
```

## Endpoints
| Method | Path | What it does |
|---|---|---|
| POST | `/shorten` | Create a short link (optional `custom_code`, 3–20 letters, digits, `-` or `_`) |
| GET | `/{code}` | Redirect to the original URL and count the click |
| GET | `/stats/{code}` | Show the URL, click count and creation time |

## Run the tests
```bash
pytest -v
```

## Files
- `main.py` – the FastAPI app and endpoints
- `database.py` – SQLite setup and a connection per request
- `shortener.py` – random code generator
- `test_main.py` – pytest tests (each test uses its own temporary database)

## Ideas to take it further
- Add an expiry date to each link
- Generate a QR code for every short URL
- Put a small web page in front of the API
