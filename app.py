"""BookBloom: a Flask + SQLite reading tracker."""
from pathlib import Path
import sqlite3
from flask import Flask, flash, redirect, render_template, request, url_for

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "bookbloom.db"
app = Flask(__name__)
app.secret_key = "bookbloom-local-dev-key"


def connect_db():
    """Open SQLite and return rows that support named-column access."""
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    """Create the library table when the app is first run."""
    with connect_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, author TEXT NOT NULL, genre TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Want to Read',
            total_pages INTEGER NOT NULL DEFAULT 0, current_page INTEGER NOT NULL DEFAULT 0,
            rating INTEGER, notes TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        db.commit()


@app.route("/")
def index():
    """Render books, summary counts, and search/filter results."""
    search = request.args.get("q", "").strip()
    status = request.args.get("status", "All")
    sql, args = "SELECT * FROM books WHERE 1=1", []
    if search:
        sql += " AND (title LIKE ? OR author LIKE ? OR genre LIKE ?)"
        term = f"%{search}%"
        args.extend([term, term, term])
    if status in ("Want to Read", "Reading", "Completed"):
        sql += " AND status=?"
        args.append(status)
    sql += " ORDER BY created_at DESC, id DESC"

    with connect_db() as db:
        books = db.execute(sql, args).fetchall()
        counts = {
            "total": db.execute("SELECT COUNT(*) FROM books").fetchone()[0],
            "reading": db.execute("SELECT COUNT(*) FROM books WHERE status='Reading'").fetchone()[0],
            "completed": db.execute("SELECT COUNT(*) FROM books WHERE status='Completed'").fetchone()[0],
            "want": db.execute("SELECT COUNT(*) FROM books WHERE status='Want to Read'").fetchone()[0],
        }
    return render_template("index.html", books=books, counts=counts,
                           search=search, status_filter=status)


@app.post("/books")
def add_book():
    """Validate the form and insert a new book."""
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    genre = request.form.get("genre", "Other").strip()
    try:
        pages = max(0, int(request.form.get("total_pages", "0") or 0))
    except ValueError:
        flash("Total pages must be a whole number.", "error")
        return redirect(url_for("index"))
    if not title or not author:
        flash("Please enter both a title and an author.", "error")
        return redirect(url_for("index"))
    with connect_db() as db:
        db.execute("INSERT INTO books(title,author,genre,total_pages) VALUES(?,?,?,?)",
                   (title, author, genre, pages))
        db.commit()
    flash(f'"{title}" was added to your library.', "success")
    return redirect(url_for("index"))


@app.post("/books/<int:book_id>/update")
def update_book(book_id):
    """Update a book's status, page count, rating, and notes."""
    status = request.form.get("status", "Want to Read")
    if status not in ("Want to Read", "Reading", "Completed"):
        flash("Choose a valid reading status.", "error")
        return redirect(url_for("index"))
    try:
        page = max(0, int(request.form.get("current_page", "0") or 0))
        rating_text = request.form.get("rating", "").strip()
        rating = int(rating_text) if rating_text else None
        if rating is not None and not 1 <= rating <= 5:
            raise ValueError
    except ValueError:
        flash("Enter a valid page number and a rating from 1 to 5.", "error")
        return redirect(url_for("index"))

    with connect_db() as db:
        book = db.execute("SELECT total_pages FROM books WHERE id=?", (book_id,)).fetchone()
        if book is None:
            flash("Book not found.", "error")
            return redirect(url_for("index"))
        if book["total_pages"]:
            page = min(page, book["total_pages"])
            if status == "Completed":
                page = book["total_pages"]
        db.execute("UPDATE books SET status=?,current_page=?,rating=?,notes=? WHERE id=?",
                   (status, page, rating, request.form.get("notes", "").strip(), book_id))
        db.commit()
    flash("Reading details saved.", "success")
    return redirect(url_for("index"))


@app.post("/books/<int:book_id>/delete")
def delete_book(book_id):
    """Delete a book from the local library."""
    with connect_db() as db:
        db.execute("DELETE FROM books WHERE id=?", (book_id,))
        db.commit()
    flash("Book removed from your library.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
