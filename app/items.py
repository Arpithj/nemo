import hmac
from datetime import date, timedelta

from flask import Blueprint, abort, current_app, flash, jsonify, redirect, render_template, request, url_for

from .db import add_item, get_db
from .matcher import find_matches

bp = Blueprint("items", __name__)

KINDS = ("lost", "found")
CATEGORIES = ("Electronics", "ID and cards", "Keys", "Books and notes", "Bags", "Clothing", "Other")
LIMITS = {"title": 80, "place": 80, "description": 500, "contact": 100, "name": 80, "message": 500}
PUBLIC_FIELDS = ("id", "kind", "title", "category", "place", "happened_on", "description")


def read_text_fields(names):
    """Return the submitted text and a list of problems with it."""
    values = {name: request.form.get(name, "").strip() for name in names}
    problems = [f"Please fill in the {name}." for name in names if not values[name]]
    problems += [f"The {name} is too long (max {LIMITS[name]} letters)." for name in names if len(values[name]) > LIMITS[name]]
    return values, problems


def get_item(item_id):
    item = get_db().execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    return item or abort(404)


def open_items(kind="", category="", q=""):
    """Items that are not returned yet and were reported recently."""
    cutoff = date.today() - timedelta(days=current_app.config["HIDE_AFTER_DAYS"])
    return get_db().execute(
        """SELECT * FROM items
           WHERE returned_on IS NULL
             AND reported_on >= :cutoff
             AND (:kind = '' OR kind = :kind)
             AND (:category = '' OR category = :category)
             AND (:q = '' OR instr(lower(title || ' ' || description || ' ' || place), lower(:q)) > 0)
           ORDER BY happened_on DESC, id DESC""",
        {"cutoff": cutoff.isoformat(), "kind": kind, "category": category, "q": q},
    ).fetchall()


def filters_from_url():
    return {name: request.args.get(name, "").strip() for name in ("kind", "category", "q")}


@bp.get("/")
def index():
    filters = filters_from_url()
    returned = get_db().execute("SELECT COUNT(*) FROM items WHERE returned_on IS NOT NULL").fetchone()[0]
    return render_template("index.html", items=open_items(**filters), filters=filters, categories=CATEGORIES, returned=returned)


@bp.route("/report", methods=["GET", "POST"])
def report():
    today = date.today().isoformat()
    if request.method == "GET":
        return render_template("report.html", form=request.args, categories=CATEGORIES, today=today)

    item, problems = read_text_fields(("title", "place", "description", "contact"))
    item["kind"] = request.form.get("kind", "")
    item["category"] = request.form.get("category", "")
    if item["kind"] not in KINDS:
        problems.append("Please choose lost or found.")
    if item["category"] not in CATEGORIES:
        problems.append("Please choose a category.")
    try:
        item["happened_on"] = date.fromisoformat(request.form.get("happened_on", "")).isoformat()
        if item["happened_on"] > today:
            problems.append("The date cannot be in the future.")
    except ValueError:
        problems.append("Please choose a date.")

    if problems:
        return render_template("report.html", form=request.form, categories=CATEGORIES, today=today, problems=problems), 400

    con = get_db()
    item_id, code = add_item(con, **item, reported_on=today)
    con.commit()
    return render_template("reported.html", item=get_item(item_id), code=code), 201


@bp.get("/items/<int:item_id>")
def detail(item_id):
    item = get_item(item_id)
    matches = [] if item["returned_on"] else find_matches(item, open_items())
    return render_template("item.html", item=item, matches=matches)


@bp.post("/items/<int:item_id>/claim")
def claim(item_id):
    item = get_item(item_id)
    if item["returned_on"]:
        abort(409, "This item has already been returned.")
    values, problems = read_text_fields(("name", "contact", "message"))
    if problems:
        for problem in problems:
            flash(problem)
    else:
        con = get_db()
        con.execute(
            "INSERT INTO claims (item_id, name, contact, message, claimed_on) VALUES (?, ?, ?, ?, ?)",
            (item_id, values["name"], values["contact"], values["message"], date.today().isoformat()),
        )
        con.commit()
        flash("Sent. The person who reported this item can now see your message.")
    return redirect(url_for("items.detail", item_id=item_id))


# shortcut: wrong codes are not rate limited, add a limit before putting this on the internet
@bp.post("/items/<int:item_id>/manage")
def manage(item_id):
    item = get_item(item_id)
    code = request.form.get("code", "").strip().upper()
    if not hmac.compare_digest(code.encode(), item["code"].encode()):
        abort(403, "That secret code is not right for this item.")
    con = get_db()
    if request.form.get("action") == "returned":
        con.execute("UPDATE items SET returned_on = ? WHERE id = ?", (date.today().isoformat(), item_id))
        con.commit()
        flash("Marked as returned.")
        return redirect(url_for("items.detail", item_id=item_id))
    claims = con.execute("SELECT * FROM claims WHERE item_id = ? ORDER BY id", (item_id,)).fetchall()
    return render_template("manage.html", item=item, code=code, claims=claims)


@bp.get("/api/items")
def api_items():
    return jsonify([{field: item[field] for field in PUBLIC_FIELDS} for item in open_items(**filters_from_url())])
