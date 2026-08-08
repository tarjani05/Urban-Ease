import os

class Config:
    # --- MySQL connection settings ---
    # Update these to match your local MySQL setup, or set the matching
    # environment variables before running the app.
    MYSQL_HOST = os.environ.get("URBANEASE_DB_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.environ.get("URBANEASE_DB_PORT", "3307"))
    MYSQL_USER = os.environ.get("URBANEASE_DB_USER", "root")
    MYSQL_PASSWORD = os.environ.get("URBANEASE_DB_PASSWORD", "")
    MYSQL_DB = os.environ.get("URBANEASE_DB_NAME", "urban_ease")

    # --- Flask settings ---
    SECRET_KEY = os.environ.get("URBANEASE_SECRET_KEY", "dev-secret-key-change-me")
