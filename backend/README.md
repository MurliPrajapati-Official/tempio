# Tempio backend (optional)

The static site works with no backend at all. Run this only if you want shared
accounts, server-side orders and stored reviews. Everything reads its
credentials from environment variables; no keys live in the code.

## 1. Configure

    cd backend
    cp .env.example .env
    # edit .env with your own SupaJSON URL + keys and a long random TEMPIO_SECRET_KEY

## 2. Install and run

    pip install -r requirements.txt
    python app.py            # development, http://localhost:5000
    # production:
    gunicorn app:app --bind 0.0.0.0:$PORT

Run it from the `backend/` folder; it serves the site files from the repo root
automatically.

## 3. Point the frontend at it

In `js/config.json` (repo root), set:

    "apiBase": "https://your-backend-domain.example.com"

Reload the site. Accounts, shared orders and stored reviews switch on by
themselves; with `apiBase` empty the site stays fully static.

## Notes

- Your backend URL and its SupaJSON keys are yours: never commit `.env`.
- The app seeds the `products` table from the same items as
  `data/products.json` on first run.
- Known limitation: passwords are hashed with plain SHA-256 to stay compatible
  with the Google Apps Script implementation. Swapping both sides to bcrypt is
  the first upgrade worth making.
