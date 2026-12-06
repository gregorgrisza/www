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
from .llm import generate_text, interpret_text

bp = Blueprint("main", __name__)


def _with_interpreted(row) -> dict:
    """Attach ``_interpreted`` to a sqlite3.Row as a plain dict."""
    result = dict(row)
    interpreted = interpret_text(result["content"])
    result["_interpreted"] = interpreted if interpreted else result["content"]
    return result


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

    conn = get_connection(db_path)
    try:
        items = conn.execute(
            "SELECT id, title, prompt, content, created_at FROM texts ORDER BY id ASC"
        ).fetchall()
    finally:
        conn.close()

    # Apply LLM interpretation; fall back to original on failure.
    items = [_with_interpreted(row) for row in items]

    return render_template("texts.html", active_menu="texts", items=items)


@bp.route("/texts/<int:item_id>")
def text_detail(item_id: int):
    db_path = current_app.config["DATABASE_PATH"]

    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT id, title, prompt, content, created_at FROM texts WHERE id = ?",
            (item_id,),
        ).fetchone()
        if row is None:
            flash("Entry not found.", "error")
            return redirect(url_for("main.texts")), 404
    finally:
        conn.close()

    interpreted = interpret_text(row["content"])
    item_data = dict(row)
    item_data["_interpreted"] = interpreted if interpreted else row["content"]

    return render_template(
        "text_detail.html",
        active_menu="texts",
        item=item_data,
    )


@bp.get("/about")
def about():
    return render_template("about.html", active_menu="about")
