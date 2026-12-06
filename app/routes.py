from functools import wraps
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from .db import get_connection
from .llm import generate_text

bp = Blueprint("main", __name__)




def auth_optional_or_required(view_func):
    """Placeholder decorator for future authentication enforcement."""

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if current_app.config.get("AUTH_ENABLED"):
            # Integrate session/JWT/OAuth check here once authentication is enabled.
            pass
        return view_func(*args, **kwargs)

    return wrapped


@bp.get("/")
def index():
    return redirect(url_for("main.texts"))


@bp.route("/texts")
def texts():
    db_path = current_app.config["DATABASE_PATH"]
    max_articles = current_app.config.get("MAX_ARTICLES", 50)

    update_timeout = current_app.config.get("UPDATE_TIMEOUT", 3600)

    conn = get_connection(db_path)
    try:
        items = conn.execute(
            "SELECT id, title, content, generated, created_at, timestamp FROM texts ORDER BY timestamp ASC LIMIT ?",
            (max_articles,),
        ).fetchall()
    finally:
        conn.close()

    # Check if the oldest article should be regenerated via LLM
    if items:
        oldest = items[0]  # first row is oldest (ORDER BY timestamp ASC)
        ts_str = oldest["timestamp"]
        if ts_str:
            try:
                from datetime import datetime, timezone

                ts = ts_str
                if " " in ts and ts.count(":") == 2:
                    dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").replace(
                        tzinfo=timezone.utc
                    )
                else:
                    dt = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc)

                if (datetime.now(timezone.utc) - dt).total_seconds() > update_timeout:
                    new_content = generate_text(oldest["content"])
                    if new_content:
                        conn2 = get_connection(db_path)
                        try:
                            conn2.execute(
                                "UPDATE texts SET generated = ?, timestamp = datetime('now') WHERE id = ?",
                                (new_content, oldest["id"]),
                            )
                            conn2.commit()
                        finally:
                            conn2.close()
            except Exception:
                pass  # silently ignore timestamp parsing failures

    return render_template("texts.html", active_menu="texts", items=items)


@bp.route("/texts/<int:item_id>")
def text_detail(item_id: int):
    db_path = current_app.config["DATABASE_PATH"]

    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT id, title, content, generated, created_at, timestamp FROM texts WHERE id = ?",
            (item_id,),
        ).fetchone()
        if row is None:
            flash("Entry not found.", "error")
            return redirect(url_for("main.texts")), 404
    finally:
        conn.close()

    item_data = dict(row)

    return render_template(
        "text_detail.html",
        active_menu="texts",
        item=item_data,
    )


@bp.get("/about")
def about():
    return render_template("about.html", active_menu="about")
