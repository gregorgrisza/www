# Simple AI Text Webpage Starter

A lightweight **Python + Flask + SQLite** starter designed for a **2 GB RAM / 60 GB SSD** Linux server, preconfigured for **VS Code Dev Containers** and debugging.

## Features
- Clean, responsive text-focused UI with two menu items: **Texts** and **About Me**.
- Simple text generation via a configurable small-LLM API (`app/llm.py`) with a safe local fallback when no API key is set.
- SQLite storage (`app/db.py`) with a placeholder `users` table and `AUTH_ENABLED` hook for adding authentication later.

## Using in VS Code
1. Open the folder in VS Code.
2. Install the **Dev Containers** extension if needed, then run **Dev Containers: Reopen in Container**.
3. Copy `.env.example` to `.env` if you want to configure `LLM_API_URL`, `LLM_API_KEY`, and `LLM_MODEL`.
4. Press `F5` (or open **Run and Debug**) and select **Python: Flask Debug**.
5. Open `http://localhost:5000`.

## Running on a 2 GB RAM Linux Server
Run Gunicorn with 1–2 workers behind Nginx:
```bash
gunicorn -w 2 -b 127.0.0.1:5000 "app:create_app()"
```
