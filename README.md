# Umesh Developer Portfolio

A responsive animated portfolio website with a Flask backend.

## Included
- `index.html` — portfolio frontend
- `static/css/style.css` — responsive styling and animations
- `static/js/main.js` — navigation, scroll reveal, progress bar and contact form
- `static/images/umesh-profile.webp` — supplied profile photo
- `app.py` — Flask backend and contact API
- `data/messages.json` — created automatically when a message is submitted

## Run locally (Android / Termux or computer)
```bash
python -m pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000`.

## Deploy on Render
1. Upload this folder to a GitHub repository.
2. Create a **Web Service** on Render and connect that repository.
3. Runtime: Python.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`
6. Deploy. Render assigns the `PORT` automatically.

## Important
The contact form stores submissions in `data/messages.json`. On some hosting plans, local files may be temporary or reset during redeploys. For permanent messages, connect a database (such as PostgreSQL) before using it as a production contact inbox. Do not add API keys or passwords to frontend files.
