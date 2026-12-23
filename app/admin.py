import csv
import hmac
import io

from flask import Blueprint, Response, current_app, flash, redirect, render_template, request, session, url_for

from .db import get_db

bp = Blueprint("admin", __name__, url_prefix="/admin")

EXPORT_FIELDS = ("id", "kind", "title", "category", "place", "happened_on", "description", "contact", "reported_on", "returned_on")


@bp.before_request
def require_pin():
    if request.endpoint != "admin.login" and not session.get("is_admin"):
        return redirect(url_for("admin.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        pin = request.form.get("pin", "")
        if hmac.compare_digest(pin.encode(), current_app.config["ADMIN_PIN"].encode()):
            session["is_admin"] = True
            return redirect(url_for("admin.index"))
        flash("Wrong PIN.")
    return render_template("admin_login.html")


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("items.index"))


@bp.get("/")
def index():
    items = get_db().execute(
        """SELECT items.*, COUNT(claims.id) AS claim_count
           FROM items LEFT JOIN claims ON claims.item_id = items.id
           GROUP BY items.id ORDER BY items.id DESC"""
    ).fetchall()
    return render_template("admin.html", items=items)


@bp.post("/items/<int:item_id>/delete")
def delete(item_id):
    con = get_db()
    con.execute("DELETE FROM items WHERE id = ?", (item_id,))
    con.commit()
    flash(f"Deleted item {item_id}.")
    return redirect(url_for("admin.index"))


def safe_cell(value):
    """Stop spreadsheet apps from running text such as =1+1 as a formula."""
    text = "" if value is None else str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


@bp.get("/export.csv")
def export():
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(EXPORT_FIELDS)
    for item in get_db().execute("SELECT * FROM items ORDER BY id"):
        writer.writerow(safe_cell(item[field]) for field in EXPORT_FIELDS)
    return Response(buffer.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=nemo-items.csv"})
