from __future__ import annotations
import csv
from pathlib import Path
from typing import Iterator

from database import LibraryDatabase

BOOKS_CSV = Path("real_books_500.csv")
MOVIES_CSV = Path("real_movies_500.csv")


def load_local_books(count: int = 500) -> list[tuple[str, str, str]]:
    if not BOOKS_CSV.exists():
        raise FileNotFoundError(f"Primary book dataset not found: {BOOKS_CSV}")

    rows: list[tuple[str, str, str]] = []
    with BOOKS_CSV.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for index, row in enumerate(reader, start=1):
            if index > count:
                break
            title = row.get("title", "").strip()
            author = row.get("author", "").strip()
            if title and author:
                rows.append((f"B{index:05}", title, author))
    if len(rows) < count:
        raise ValueError(f"Only found {len(rows)} books in {BOOKS_CSV}, expected {count}.")
    return rows


def load_local_movies(count: int = 500) -> list[tuple[str, str, str]]:
    if not MOVIES_CSV.exists():
        raise FileNotFoundError(f"Primary movie dataset not found: {MOVIES_CSV}")

    rows: list[tuple[str, str, str]] = []
    with MOVIES_CSV.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for index, row in enumerate(reader, start=1):
            if index > count:
                break
            title = row.get("title", "").strip()
            director = row.get("director", "").strip()
            if title and director:
                rows.append((f"D{index:05}", title, director))
    if len(rows) < count:
        raise ValueError(f"Only found {len(rows)} movies in {MOVIES_CSV}, expected {count}.")
    return rows


def seed_books(db: LibraryDatabase, count: int = 500) -> None:
    books = load_local_books(count)
    cursor = db.connection.cursor()
    cursor.execute("BEGIN TRANSACTION")
    cursor.executemany("INSERT INTO books (item_id, title, author) VALUES (?, ?, ?)", books)
    db.connection.commit()


def seed_dvds(db: LibraryDatabase, count: int = 500) -> None:
    movies = load_local_movies(count)
    cursor = db.connection.cursor()
    cursor.execute("BEGIN TRANSACTION")
    cursor.executemany("INSERT INTO dvds (item_id, title, director) VALUES (?, ?, ?)", movies)
    db.connection.commit()


def main() -> None:
    db = LibraryDatabase("library.db")
    db.reset_database()

    db.connection.execute("BEGIN TRANSACTION")
    db.add_user("M001", "Alice", "member")
    db.add_user("M002", "Marcus", "member")
    db.add_user("L001", "Jasmine", "librarian", badge_number="B-100")
    db.connection.commit()

    seed_books(db, 500)
    seed_dvds(db, 500)

    db.close()
    print(f"Seeded {db.db_path} with {500} books and {500} DVDs from the local primary dataset.")


if __name__ == "__main__":
    main()
