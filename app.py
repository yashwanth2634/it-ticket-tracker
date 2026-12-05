import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_NAME = "tickets.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            asset_tag TEXT,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    status_filter = request.args.get("status", "All")
    conn = get_db_connection()

    if status_filter != "All":
        tickets = conn.execute(
            "SELECT * FROM tickets WHERE status = ? ORDER BY id DESC",
            (status_filter,),
        ).fetchall()
    else:
        tickets = conn.execute(
            "SELECT * FROM tickets ORDER BY id DESC"
        ).fetchall()

    all_tickets = conn.execute("SELECT status FROM tickets").fetchall()
    conn.close()

    counts = {
        "total": len(all_tickets),
        "open": sum(1 for t in all_tickets if t["status"] == "Open"),
        "in_progress": sum(1 for t in all_tickets if t["status"] == "In Progress"),
        "resolved": sum(1 for t in all_tickets if t["status"] == "Resolved"),
    }

    return render_template(
        "index.html",
        tickets=tickets,
        counts=counts,
        current_filter=status_filter,
    )


@app.route("/create", methods=["POST"])
def create_ticket():
    title = request.form["title"].strip()
    category = request.form["category"]
    priority = request.form["priority"]
    asset_tag = request.form.get("asset_tag", "").strip() or "N/A"
    created_at = datetime.now().strftime("%d %b %Y, %I:%M %p")

    if title:
        conn = get_db_connection()
        conn.execute(
            """
            INSERT INTO tickets (title, category, priority, asset_tag, status, created_at)
            VALUES (?, ?, ?, ?, 'Open', ?)
            """,
            (title, category, priority, asset_tag, created_at),
        )
        conn.commit()
        conn.close()

    return redirect(url_for("index"))


@app.route("/update/<int:ticket_id>", methods=["POST"])
def update_status(ticket_id):
    new_status = request.form["status"]
    conn = get_db_connection()
    conn.execute(
        "UPDATE tickets SET status = ? WHERE id = ?",
        (new_status, ticket_id),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:ticket_id>", methods=["POST"])
def delete_ticket(ticket_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)