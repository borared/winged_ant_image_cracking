"""Production entry point.

Windows:  python wsgi.py            (uses waitress)
Linux:    gunicorn -w 4 wsgi:app
"""
import os

from app import create_app

app = create_app("prod")

if __name__ == "__main__":
    from waitress import serve

    serve(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8000")), threads=8)
