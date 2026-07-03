from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple

from database import LibraryDatabase


class LibraryItem(ABC):
    """Abstract base class for library items.

    Inheritance: Book and DVD inherit from this shared interface.
    Polymorphism: Both implement checkout() and return_item() with SQL-backed behavior.
    Encapsulation: Database access is hidden behind the DAO and item methods.
    """

    def __init__(self, item_id: str, title: str, db: LibraryDatabase) -> None:
        self._item_id = item_id
        self._title = title
        self._db = db

    @property
    def item_id(self) -> str:
        return self._item_id

    @property
    def title(self) -> str:
        return self._title

    @abstractmethod
    def checkout(self, user_id: str) -> Tuple[bool, str]:
        raise NotImplementedError

    @abstractmethod
    def return_item(self) -> Tuple[bool, str]:
        raise NotImplementedError


class Book(LibraryItem):
    """Book concrete item with SQL-backed operations."""

    def __init__(self, item_id: str, title: str, author: str, db: LibraryDatabase) -> None:
        super().__init__(item_id, title, db)
        self._author = author

    @property
    def author(self) -> str:
        return self._author

    def checkout(self, user_id: str) -> Tuple[bool, str]:
        success, message = self._db.borrow_book(self.item_id, user_id)
        if success:
            message = f"{message} [System]: Book '{self.title}' checked out by {user_id}."
        return success, message

    def return_item(self) -> Tuple[bool, str]:
        success, message = self._db.return_book(self.item_id)
        return success, message


class DVD(LibraryItem):
    """DVD concrete item with stricter borrowing rules."""

    def __init__(self, item_id: str, title: str, director: str, db: LibraryDatabase) -> None:
        super().__init__(item_id, title, db)
        self._director = director

    @property
    def director(self) -> str:
        return self._director

    def checkout(self, user_id: str) -> Tuple[bool, str]:
        borrowed_count = self._db.get_borrowed_count(user_id)
        success, message = self._db.borrow_dvd(self.item_id, user_id, borrowed_count)
        if success:
            message = f"{message} [System]: DVD '{self.title}' checked out by {user_id}."
        return success, message

    def return_item(self) -> Tuple[bool, str]:
        success, message = self._db.return_dvd(self.item_id)
        return success, message


class User(ABC):
    """Abstract user base class."""

    def __init__(self, user_id: str, name: str, db: LibraryDatabase) -> None:
        self._user_id = user_id
        self._name = name
        self._db = db

    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def name(self) -> str:
        return self._name

    @abstractmethod
    def role(self) -> str:
        raise NotImplementedError


class Member(User):
    """Member can borrow and return items."""

    def role(self) -> str:
        return "member"

    def borrowed_items(self) -> List[Dict[str, Any]]:
        return self._db.list_borrowed_items(self.user_id)


class Librarian(User):
    """Librarian user with badge number."""

    def __init__(self, user_id: str, name: str, badge_number: str, db: LibraryDatabase) -> None:
        super().__init__(user_id, name, db)
        self._badge_number = badge_number

    def role(self) -> str:
        return "librarian"

    @property
    def badge_number(self) -> str:
        return self._badge_number


class LibrarySystem:
    """Controller that ships OOP domain logic while delegating SQL to the DAO."""

    def __init__(self, db: LibraryDatabase) -> None:
        self._db = db

    def register_user(self, user: User) -> Tuple[bool, str]:
        if isinstance(user, Member):
            return self._db.add_user(user.user_id, user.name, "member")
        if isinstance(user, Librarian):
            return self._db.add_user(user.user_id, user.name, "librarian", badge_number=user.badge_number)
        return False, "Invalid user type."

    def add_book(self, item_id: str, title: str, author: str) -> Tuple[bool, str]:
        return self._db.add_book(item_id, title, author)

    def add_dvd(self, item_id: str, title: str, director: str) -> Tuple[bool, str]:
        return self._db.add_dvd(item_id, title, director)

    def get_item_type(self, item_id: str) -> Optional[str]:
        if self._db.get_book(item_id):
            return "Book"
        if self._db.get_dvd(item_id):
            return "DVD"
        return None

    def borrow_item(self, user_id: str, item_id: str) -> Tuple[bool, str]:
        item_type = self.get_item_type(item_id)
        if item_type == "Book":
            book_data = self._db.get_book(item_id)
            item = Book(item_id, book_data["title"], book_data["author"], self._db)
            return item.checkout(user_id)
        if item_type == "DVD":
            dvd_data = self._db.get_dvd(item_id)
            item = DVD(item_id, dvd_data["title"], dvd_data["director"], self._db)
            return item.checkout(user_id)
        return False, f"No item found with ID '{item_id}'."

    def return_item(self, item_id: str) -> Tuple[bool, str]:
        item_type = self.get_item_type(item_id)
        if item_type == "Book":
            book_data = self._db.get_book(item_id)
            item = Book(item_id, book_data["title"], book_data["author"], self._db)
            return item.return_item()
        if item_type == "DVD":
            dvd_data = self._db.get_dvd(item_id)
            item = DVD(item_id, dvd_data["title"], dvd_data["director"], self._db)
            return item.return_item()
        return False, f"No item found with ID '{item_id}'."

    def list_books(self, search: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        return self._db.list_books(search, limit, offset)

    def list_dvds(self, search: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        return self._db.list_dvds(search, limit, offset)

    def count_books(self, search: Optional[str] = None) -> int:
        return self._db.count_books(search)

    def count_dvds(self, search: Optional[str] = None) -> int:
        return self._db.count_dvds(search)

    def borrowed_items_for_member(self, user_id: str) -> List[Dict[str, Any]]:
        return self._db.list_borrowed_items(user_id)

    def dashboard_stats(self) -> Dict[str, int]:
        return {
            "total_books": self._db.count_books(),
            "total_dvds": self._db.count_dvds(),
            "total_members": self._db.count_members(),
            "total_librarians": self._db.count_librarians(),
        }

    def list_active_users(self) -> List[Dict[str, Any]]:
        return self._db.list_active_users()

    def close(self) -> None:
        self._db.close()
