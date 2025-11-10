import os
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "library.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "change-me")


CREATE_BOOKS_TABLE = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    year INTEGER,
    genre TEXT,
    notes TEXT
);
"""


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with closing(get_db_connection()) as connection:
        connection.executescript(CREATE_BOOKS_TABLE)
        connection.commit()


def parse_year(value: str | None) -> int | None:
    if not value:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


@app.before_first_request
def initialize_database():
    init_db()


@app.context_processor
def inject_dates():
    return {"current_year": datetime.now().year}


@app.route("/")
def list_books():
    query = "SELECT id, title, author, year, genre FROM books ORDER BY title COLLATE NOCASE"
    with closing(get_db_connection()) as connection:
        books = connection.execute(query).fetchall()
    return render_template("books/list.html", books=books)


@app.route("/book/new", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        year = parse_year(request.form.get("year"))
        genre = request.form.get("genre", "").strip()
        notes = request.form.get("notes", "").strip()

        if not title or not author:
            flash("El título y el autor son obligatorios.", "error")
            return render_template("books/form.html", book=request.form, form_action=url_for("add_book"), heading="Agregar libro")

        with closing(get_db_connection()) as connection:
            connection.execute(
                "INSERT INTO books (title, author, year, genre, notes) VALUES (?, ?, ?, ?, ?)",
                (title, author, year, genre or None, notes or None),
            )
            connection.commit()

        flash("Libro agregado exitosamente.", "success")
        return redirect(url_for("list_books"))

    return render_template("books/form.html", book=None, form_action=url_for("add_book"), heading="Agregar libro")


@app.route("/book/<int:book_id>/edit", methods=["GET", "POST"])
def edit_book(book_id: int):
    with closing(get_db_connection()) as connection:
        book = connection.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()

    if book is None:
        flash("El libro solicitado no existe.", "error")
        return redirect(url_for("list_books"))

    book_data = dict(book)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        year = parse_year(request.form.get("year"))
        genre = request.form.get("genre", "").strip()
        notes = request.form.get("notes", "").strip()

        if not title or not author:
            flash("El título y el autor son obligatorios.", "error")
            book_data.update(request.form.to_dict())
            return render_template(
                "books/form.html",
                book=book_data,
                form_action=url_for("edit_book", book_id=book_id),
                heading="Actualizar libro",
            )

        with closing(get_db_connection()) as connection:
            connection.execute(
                "UPDATE books SET title = ?, author = ?, year = ?, genre = ?, notes = ? WHERE id = ?",
                (title, author, year, genre or None, notes or None, book_id),
            )
            connection.commit()

        flash("Libro actualizado correctamente.", "success")
        return redirect(url_for("list_books"))

    return render_template(
        "books/form.html",
        book=book_data,
        form_action=url_for("edit_book", book_id=book_id),
        heading="Actualizar libro",
    )


@app.route("/book/<int:book_id>/delete", methods=["GET", "POST"])
def delete_book(book_id: int):
    with closing(get_db_connection()) as connection:
        book = connection.execute("SELECT id, title, author FROM books WHERE id = ?", (book_id,)).fetchone()

    if book is None:
        flash("El libro solicitado no existe.", "error")
        return redirect(url_for("list_books"))

    if request.method == "POST":
        with closing(get_db_connection()) as connection:
            connection.execute("DELETE FROM books WHERE id = ?", (book_id,))
            connection.commit()
        flash("Libro eliminado.", "success")
        return redirect(url_for("list_books"))

    return render_template("books/delete_confirm.html", book=book)


@app.route("/search")
def search_books():
    term = request.args.get("q", "").strip()
    books = []
    if term:
        like_term = f"%{term}%"
        query = (
            "SELECT id, title, author, year, genre FROM books "
            "WHERE title LIKE ? OR author LIKE ? OR genre LIKE ? ORDER BY title COLLATE NOCASE"
        )
        with closing(get_db_connection()) as connection:
            books = connection.execute(query, (like_term, like_term, like_term)).fetchall()

    return render_template("books/search_results.html", term=term, books=books)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
