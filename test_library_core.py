import unittest
from library_core import Book, DVD, Librarian, LibrarySystem, Member


class TestLibraryCore(unittest.TestCase):
    def setUp(self) -> None:
        self.system = LibrarySystem()
        self.member = Member("M001", "Alice")
        self.librarian = Librarian("L001", "Jasmine", badge_number="B-100")
        self.system.register_user(self.member)
        self.system.register_user(self.librarian)

        self.book = Book("B001", "The Great Gatsby", author="F. Scott Fitzgerald")
        self.dvd = DVD("D001", "Inception", director="Christopher Nolan")
        self.system.add_item(self.book)
        self.system.add_item(self.dvd)

    def test_add_duplicate_item_fails(self) -> None:
        duplicate = Book("B001", "Duplicate", author="Author")
        success, message = self.system.add_item(duplicate)
        self.assertFalse(success)
        self.assertIn("already exists", message)

    def test_register_duplicate_user_fails(self) -> None:
        duplicate_member = Member("M001", "Bob")
        success, message = self.system.register_user(duplicate_member)
        self.assertFalse(success)
        self.assertIn("already exists", message)

    def test_member_can_borrow_book(self) -> None:
        success, message = self.system.borrow_item(self.member.user_id, self.book.item_id)
        self.assertTrue(success)
        self.assertTrue(self.book.is_borrowed)
        self.assertIn(self.book.item_id, self.member.borrowed_items)
        self.assertIn("Book", message)

    def test_member_can_return_book(self) -> None:
        self.system.borrow_item(self.member.user_id, self.book.item_id)
        success, message = self.system.return_item(self.book.item_id)
        self.assertTrue(success)
        self.assertFalse(self.book.is_borrowed)
        self.assertNotIn(self.book.item_id, self.member.borrowed_items)

    def test_member_can_borrow_dvd_under_limit(self) -> None:
        success, message = self.system.borrow_item(self.member.user_id, self.dvd.item_id)
        self.assertTrue(success)
        self.assertTrue(self.dvd.is_borrowed)
        self.assertIn("DVD", message)

    def test_member_cannot_borrow_dvd_over_limit(self) -> None:
        self.system.add_item(DVD("D002", "Interstellar", director="Christopher Nolan"))
        self.system.add_item(DVD("D003", "Dunkirk", director="Christopher Nolan"))
        self.system.borrow_item(self.member.user_id, "D001")
        self.system.borrow_item(self.member.user_id, "D002")
        success, message = self.system.borrow_item(self.member.user_id, "D003")
        self.assertFalse(success)
        self.assertIn("already has", message)

    def test_librarian_cannot_borrow_item(self) -> None:
        success, message = self.system.borrow_item(self.librarian.user_id, self.book.item_id)
        self.assertFalse(success)
        self.assertIn("Only members", message)

    def test_returning_non_borrowed_item_fails(self) -> None:
        success, message = self.system.return_item(self.dvd.item_id)
        self.assertFalse(success)
        self.assertIn("not currently borrowed", message)

    def test_list_available_items_excludes_borrowed(self) -> None:
        self.system.borrow_item(self.member.user_id, self.book.item_id)
        available = self.system.list_available_items()
        self.assertNotIn(self.book, available)
        self.assertIn(self.dvd, available)

    def test_list_borrowed_items_for_member(self) -> None:
        self.system.borrow_item(self.member.user_id, self.book.item_id)
        success, borrowed_items = self.system.list_borrowed_items(self.member.user_id)
        self.assertTrue(success)
        self.assertEqual(len(borrowed_items), 1)
        self.assertEqual(borrowed_items[0].item_id, self.book.item_id)


if __name__ == "__main__":
    unittest.main()
