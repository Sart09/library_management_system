from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

SQLLogger = Callable[[str], None]


class LibraryDatabase:
    """Data Access Object for the SQLite library database.

    This class encapsulates all SQL queries so UI and business logic remain
    decoupled from raw SQL statements.
    """

    def __init__(self, db_path: str = "library.db", logger: Optional[SQLLogger] = None) -> None:
        self.db_path = Path(db_path)
        self.logger = logger
        self.connection = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self._initialize_database()

    def _log(self, sql: str, params: Tuple[Any, ...] = ()) -> None:
        if self.logger:
            if params:
                self.logger(f"[SQL]: {sql} {params}")
            else:
                self.logger(f"[SQL]: {sql}")

    def _execute(self, query: str, params: Tuple[Any, ...] = ()) -> sqlite3.Cursor:
        self._log(query, params)
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        self.connection.commit()
        return cursor

    def _initialize_database(self) -> None:
        self._execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                badge_number TEXT
            )
            """
        )
        self._execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                item_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                is_borrowed INTEGER NOT NULL DEFAULT 0,
                borrowed_by TEXT
            )
            """
        )
        self._execute(
            """
            CREATE TABLE IF NOT EXISTS dvds (
                item_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                director TEXT NOT NULL,
                is_borrowed INTEGER NOT NULL DEFAULT 0,
                borrowed_by TEXT
            )
            """
        )
        self._execute("CREATE INDEX IF NOT EXISTS idx_books_title ON books(title)")
        self._execute("CREATE INDEX IF NOT EXISTS idx_books_author ON books(author)")
        self._execute("CREATE INDEX IF NOT EXISTS idx_dvds_title ON dvds(title)")
        self._execute("CREATE INDEX IF NOT EXISTS idx_dvds_director ON dvds(director)")

    def reset_database(self) -> None:
        self._execute("DROP TABLE IF EXISTS users")
        self._execute("DROP TABLE IF EXISTS books")
        self._execute("DROP TABLE IF EXISTS dvds")
        self._initialize_database()

    def add_user(self, user_id: str, name: str, role: str, badge_number: Optional[str] = None) -> Tuple[bool, str]:
        try:
            self._execute(
                "INSERT INTO users (user_id, name, role, badge_number) VALUES (?, ?, ?, ?)",
                (user_id, name, role, badge_number),
            )
            return True, f"[System]: Added user {role} '{name}' ({user_id})."
        except sqlite3.IntegrityError:
            return False, f"User with ID '{user_id}' already exists."

    def add_book(self, item_id: str, title: str, author: str) -> Tuple[bool, str]:
        try:
            self._execute(
                "INSERT INTO books (item_id, title, author) VALUES (?, ?, ?)",
                (item_id, title, author),
            )
            return True, f"[System]: Added Book '{title}' ({item_id})."
        except sqlite3.IntegrityError:
            return False, f"Book with ID '{item_id}' already exists."

    def add_dvd(self, item_id: str, title: str, director: str) -> Tuple[bool, str]:
        try:
            self._execute(
                "INSERT INTO dvds (item_id, title, director) VALUES (?, ?, ?)",
                (item_id, title, director),
            )
            return True, f"[System]: Added DVD '{title}' ({item_id})."
        except sqlite3.IntegrityError:
            return False, f"DVD with ID '{item_id}' already exists."

    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        cursor = self._execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_book(self, item_id: str) -> Optional[Dict[str, Any]]:
        cursor = self._execute("SELECT * FROM books WHERE item_id = ?", (item_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_dvd(self, item_id: str) -> Optional[Dict[str, Any]]:
        cursor = self._execute("SELECT * FROM dvds WHERE item_id = ?", (item_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_all_books(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        return self.list_books(None, limit, offset)

    def search_books(self, search: str, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        return self.list_books(search, limit, offset)

    def list_books(self, search: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        if search:
            query = "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY title LIMIT ? OFFSET ?"
            return [dict(row) for row in self._execute(query, (f"%{search}%", f"%{search}%", limit, offset)).fetchall()]
        query = "SELECT * FROM books ORDER BY title LIMIT ? OFFSET ?"
        return [dict(row) for row in self._execute(query, (limit, offset)).fetchall()]

    def get_all_dvds(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        return self.list_dvds(None, limit, offset)

    def search_dvds(self, search: str, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        return self.list_dvds(search, limit, offset)

    def list_dvds(self, search: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        if search:
            query = "SELECT * FROM dvds WHERE title LIKE ? OR director LIKE ? ORDER BY title LIMIT ? OFFSET ?"
            return [dict(row) for row in self._execute(query, (f"%{search}%", f"%{search}%", limit, offset)).fetchall()]
        query = "SELECT * FROM dvds ORDER BY title LIMIT ? OFFSET ?"
        return [dict(row) for row in self._execute(query, (limit, offset)).fetchall()]

    def search_items(self, search: str, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        query = """
            SELECT item_id, title, author AS creator, 'Book' AS item_type, is_borrowed, borrowed_by
            FROM books
            WHERE title LIKE ? OR author LIKE ?
            UNION ALL
            SELECT item_id, title, director AS creator, 'DVD' AS item_type, is_borrowed, borrowed_by
            FROM dvds
            WHERE title LIKE ? OR director LIKE ?
            ORDER BY title
            LIMIT ? OFFSET ?
        """
        params = (f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%", limit, offset)
        return [dict(row) for row in self._execute(query, params).fetchall()]

    def list_available_books(self) -> List[Dict[str, Any]]:
        return [dict(row) for row in self._execute("SELECT * FROM books WHERE is_borrowed = 0 ORDER BY title").fetchall()]

    def list_available_dvds(self) -> List[Dict[str, Any]]:
        return [dict(row) for row in self._execute("SELECT * FROM dvds WHERE is_borrowed = 0 ORDER BY title").fetchall()]

    def list_borrowed_items(self, user_id: str) -> List[Dict[str, Any]]:
        books = [dict(row) for row in self._execute("SELECT *, 'Book' AS item_type FROM books WHERE borrowed_by = ? ORDER BY title", (user_id,)).fetchall()]
        dvds = [dict(row) for row in self._execute("SELECT *, 'DVD' AS item_type FROM dvds WHERE borrowed_by = ? ORDER BY title", (user_id,)).fetchall()]
        return books + dvds

    def list_all_items(self) -> List[Dict[str, Any]]:
        books = [dict(row) for row in self._execute("SELECT *, 'Book' AS item_type FROM books ORDER BY title").fetchall()]
        dvds = [dict(row) for row in self._execute("SELECT *, 'DVD' AS item_type FROM dvds ORDER BY title").fetchall()]
        return books + dvds

    def get_borrowed_count(self, user_id: str) -> int:
        query = """
            SELECT
                (SELECT COUNT(*) FROM books WHERE borrowed_by = ?) +
                (SELECT COUNT(*) FROM dvds WHERE borrowed_by = ?)
        """
        cursor = self._execute(query, (user_id, user_id))
        return int(cursor.fetchone()[0])

    def borrow_book(self, item_id: str, user_id: str) -> Tuple[bool, str]:
        book = self.get_book(item_id)
        if not book:
            return False, f"No Book found with ID '{item_id}'."
        if book["is_borrowed"]:
            return False, f"Book '{book['title']}' is already borrowed."
        self._execute(
            "UPDATE books SET is_borrowed = 1, borrowed_by = ? WHERE item_id = ?",
            (user_id, item_id),
        )
        return True, f"[Polymorphism]: <class 'library_core.Book'> checkout() invoked."

    def borrow_dvd(self, item_id: str, user_id: str, borrowed_count: int) -> Tuple[bool, str]:
        dvd = self.get_dvd(item_id)
        if not dvd:
            return False, f"No DVD found with ID '{item_id}'."
        if dvd["is_borrowed"]:
            return False, f"DVD '{dvd['title']}' is already borrowed."
        if borrowed_count >= 2:
            return False, f"User '{user_id}' already has {borrowed_count} borrowed items and cannot borrow another DVD."
        self._execute(
            "UPDATE dvds SET is_borrowed = 1, borrowed_by = ? WHERE item_id = ?",
            (user_id, item_id),
        )
        return True, f"[Polymorphism]: <class 'library_core.DVD'> checkout() invoked."

    def return_book(self, item_id: str) -> Tuple[bool, str]:
        book = self.get_book(item_id)
        if not book:
            return False, f"No Book found with ID '{item_id}'."
        if not book["is_borrowed"]:
            return False, f"Book '{book['title']}' is not currently borrowed."
        self._execute(
            "UPDATE books SET is_borrowed = 0, borrowed_by = NULL WHERE item_id = ?",
            (item_id,),
        )
        return True, f"Book '{book['title']}' returned successfully."

    def return_dvd(self, item_id: str) -> Tuple[bool, str]:
        dvd = self.get_dvd(item_id)
        if not dvd:
            return False, f"No DVD found with ID '{item_id}'."
        if not dvd["is_borrowed"]:
            return False, f"DVD '{dvd['title']}' is not currently borrowed."
        self._execute(
            "UPDATE dvds SET is_borrowed = 0, borrowed_by = NULL WHERE item_id = ?",
            (item_id,),
        )
        return True, f"DVD '{dvd['title']}' returned successfully."

    def count_books(self, search: Optional[str] = None) -> int:
        if search:
            query = "SELECT COUNT(*) FROM books WHERE title LIKE ? OR author LIKE ?"
            cursor = self._execute(query, (f"%{search}%", f"%{search}%"))
        else:
            cursor = self._execute("SELECT COUNT(*) FROM books")
        return int(cursor.fetchone()[0])

    def count_dvds(self, search: Optional[str] = None) -> int:
        if search:
            query = "SELECT COUNT(*) FROM dvds WHERE title LIKE ? OR director LIKE ?"
            cursor = self._execute(query, (f"%{search}%", f"%{search}%"))
        else:
            cursor = self._execute("SELECT COUNT(*) FROM dvds")
        return int(cursor.fetchone()[0])

    def count_members(self) -> int:
        cursor = self._execute("SELECT COUNT(*) FROM users WHERE role = 'member'")
        return int(cursor.fetchone()[0])

    def count_librarians(self) -> int:
        cursor = self._execute("SELECT COUNT(*) FROM users WHERE role = 'librarian'")
        return int(cursor.fetchone()[0])

    def list_active_users(self) -> List[Dict[str, Any]]:
        return [dict(row) for row in self._execute("SELECT * FROM users ORDER BY name").fetchall()]

    def close(self) -> None:
        self.connection.close()
