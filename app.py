import tkinter as tk
from tkinter import ttk
from typing import Optional

import customtkinter as ctk
from database import LibraryDatabase
from library_core import Librarian, LibrarySystem, Member

PAGE_SIZE = 50


class LibraryApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Library Management System")
        self.geometry("1180x760")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.book_search_job: Optional[str] = None
        self.dvd_search_job: Optional[str] = None
        self.book_page = 0
        self.dvd_page = 0
        self.console_visible = True

        self.db = LibraryDatabase("library.db", logger=self._log_message)
        self.library = LibrarySystem(self.db)
        self.active_user_id = "M001"
        self.current_role = "member"
        self.active_tab = "Dashboard"

        self._ensure_default_users()
        self._build_ui()
        self.show_dashboard()

    def _ensure_default_users(self) -> None:
        self.library.register_user(Member("M001", "Alice", self.db))
        self.library.register_user(Member("M002", "Marcus", self.db))
        self.library.register_user(Librarian("L001", "Jasmine", badge_number="B-100", db=self.db))

    def _build_ui(self) -> None:
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.sidebar_frame = ctk.CTkFrame(self, width=240, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(10, weight=1)

        ctk.CTkLabel(
            self.sidebar_frame,
            text="Library Menu",
            font=ctk.CTkFont(size=22, weight="bold"),
        ).grid(row=0, column=0, padx=24, pady=(24, 12), sticky="w")

        self.role_label = ctk.CTkLabel(self.sidebar_frame, text="Role: Member", anchor="w")
        self.role_label.grid(row=1, column=0, padx=24, pady=(0, 24), sticky="w")

        self._create_sidebar_button("Dashboard", self.show_dashboard, 2)
        self._create_sidebar_button("Books", self.show_books_view, 3)
        self._create_sidebar_button("DVDs", self.show_dvds_view, 4)
        self._create_sidebar_button("My Account", self.show_account_view, 5)
        self._create_sidebar_button("Admin", self.show_admin_view, 6)

        ctk.CTkButton(
            self.sidebar_frame,
            text="Login as Member",
            command=self.login_as_member,
            fg_color="#2563eb",
        ).grid(row=7, column=0, padx=24, pady=(24, 8), sticky="ew")
        ctk.CTkButton(
            self.sidebar_frame,
            text="Login as Librarian",
            command=self.login_as_librarian,
            fg_color="#10b981",
        ).grid(row=8, column=0, padx=24, pady=(0, 20), sticky="ew")
        ctk.CTkButton(
            self.sidebar_frame,
            text="Toggle Console",
            command=self.toggle_console,
        ).grid(row=9, column=0, padx=24, pady=(0, 20), sticky="ew")

        self.content_frame = ctk.CTkFrame(self, corner_radius=0)
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 10), pady=10)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure(
            "Treeview",
            background="#0f172a",
            fieldbackground="#0f172a",
            foreground="#f8fafc",
            rowheight=26,
            bordercolor="#334155",
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "Treeview.Heading",
            background="#1f2937",
            foreground="#e2e8f0",
            font=("Segoe UI", 11, "bold"),
            borderwidth=0,
        )
        self.style.map(
            "Treeview",
            background=[("selected", "#2563eb")],
            foreground=[("selected", "#ffffff")],
        )

        self.console_frame = ctk.CTkFrame(self, height=180)
        self.console_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=(10, 10), pady=(0, 10))
        self.console_frame.grid_columnconfigure(0, weight=1)
        self.console_frame.grid_rowconfigure(0, weight=1)

        self.console = ctk.CTkTextbox(self.console_frame, width=200, height=180)
        self.console.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.console.configure(state="disabled")
        self._log_message("[System]: Application initialized.")

    def _create_sidebar_button(self, label: str, command: callable, row: int) -> None:
        ctk.CTkButton(self.sidebar_frame, text=label, command=command).grid(
            row=row, column=0, padx=24, pady=8, sticky="ew"
        )

    def _clear_content(self) -> None:
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def toggle_console(self) -> None:
        self.console_visible = not self.console_visible
        if self.console_visible:
            self.console_frame.grid()
        else:
            self.console_frame.grid_remove()

    def login_as_member(self) -> None:
        self.current_role = "member"
        self.active_user_id = "M001"
        self.role_label.configure(text="Role: Member")
        self._log_message("[System]: Switched to Member role.")
        self.show_dashboard()

    def login_as_librarian(self) -> None:
        self.current_role = "librarian"
        self.active_user_id = "L001"
        self.role_label.configure(text="Role: Librarian")
        self._log_message("[System]: Switched to Librarian role.")
        self.show_dashboard()

    def show_dashboard(self) -> None:
        self.active_tab = "Dashboard"
        self._clear_content()

        stats = self.library.dashboard_stats()

        header = ctk.CTkLabel(
            self.content_frame,
            text="Dashboard",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        header.grid(row=0, column=0, sticky="w", padx=24, pady=(24, 12))

        stats_frame = ctk.CTkFrame(self.content_frame)
        stats_frame.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 20))
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self._create_stat_card(stats_frame, 0, "Total Books", stats["total_books"])
        self._create_stat_card(stats_frame, 1, "Total DVDs", stats["total_dvds"])
        self._create_stat_card(stats_frame, 2, "Members", stats["total_members"])
        self._create_stat_card(stats_frame, 3, "Librarians", stats["total_librarians"])

        active_frame = ctk.CTkFrame(self.content_frame)
        active_frame.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        active_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            active_frame,
            text="Registered Users",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 10))

        user_box = ctk.CTkTextbox(active_frame, width=650, height=240)
        user_box.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        user_box.configure(state="normal")
        for user in self.library.list_active_users():
            user_box.insert("end", f"{user['name']} ({user['role'].title()})\n")
        user_box.configure(state="disabled")

    def _create_stat_card(self, parent: ctk.CTkFrame, column: int, label: str, value: int) -> None:
        card = ctk.CTkFrame(parent, fg_color="#111827", corner_radius=12)
        card.grid(row=0, column=column, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=14)).pack(anchor="w", padx=16, pady=(16, 6))
        ctk.CTkLabel(
            card,
            text=str(value),
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#93c5fd",
        ).pack(anchor="w", padx=16, pady=(0, 16))

    def show_books_view(self) -> None:
        self.active_tab = "Books"
        self._clear_content()
        self.book_page = 0

        header_frame = ctk.CTkFrame(self.content_frame)
        header_frame.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 12))
        header_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header_frame,
            text="Books",
            font=ctk.CTkFont(size=26, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        self.book_search_var = ctk.StringVar()
        self.book_search_var.trace_add("write", self._schedule_book_search)
        ctk.CTkEntry(
            header_frame,
            placeholder_text="Search books by title or author...",
            textvariable=self.book_search_var,
        ).grid(row=0, column=1, sticky="ew", padx=(20, 0))

        self.books_frame, self.books_tree = self._create_treeview(["ID", "Title", "Author", "Status"])
        self.books_frame.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 8))
        self.content_frame.grid_rowconfigure(1, weight=1)

        page_frame = ctk.CTkFrame(self.content_frame)
        page_frame.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 16))
        page_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(page_frame, text="Previous", command=self._previous_book_page).grid(row=0, column=0, padx=(0, 10))
        self.book_page_label = ctk.CTkLabel(page_frame, text="Page 1 of 1")
        self.book_page_label.grid(row=0, column=1)
        ctk.CTkButton(page_frame, text="Next", command=self._next_book_page).grid(row=0, column=2, padx=(10, 0))

        ctk.CTkButton(
            self.content_frame,
            text="Borrow Selected Book",
            command=self._borrow_selected_book,
        ).grid(row=3, column=0, sticky="w", padx=24, pady=(0, 20))

        self._refresh_books()

    def _schedule_book_search(self, *_) -> None:
        if self.book_search_job is not None:
            self.after_cancel(self.book_search_job)
        self.book_search_job = self.after(300, self._refresh_books)

    def _refresh_books(self) -> None:
        search = self.book_search_var.get().strip()
        total_books = self.library.count_books(search)
        page_count = max(1, (total_books + PAGE_SIZE - 1) // PAGE_SIZE)
        self.book_page = min(max(self.book_page, 0), page_count - 1)

        books = self.library.list_books(search, limit=PAGE_SIZE, offset=self.book_page * PAGE_SIZE)
        self.books_tree.delete(*self.books_tree.get_children())
        for book in books:
            status = "Borrowed" if book["is_borrowed"] else "Available"
            self.books_tree.insert(
                "",
                "end",
                values=(book["item_id"], book["title"], book["author"], status),
            )
        self.book_page_label.configure(text=f"Page {self.book_page + 1} of {page_count}")

    def _previous_book_page(self) -> None:
        if self.book_page > 0:
            self.book_page -= 1
            self._refresh_books()

    def _next_book_page(self) -> None:
        self.book_page += 1
        self._refresh_books()

    def _borrow_selected_book(self) -> None:
        selected = self.books_tree.selection()
        if not selected:
            self._log_message("[Error]: Select a book to borrow.")
            return
        item_id = self.books_tree.item(selected[0])["values"][0]
        success, message = self.library.borrow_item(self.active_user_id, item_id)
        self._log_message(message)
        self._refresh_books()
        if self.active_tab == "My Account":
            self.show_account_view()

    def show_dvds_view(self) -> None:
        self.active_tab = "DVDs"
        self._clear_content()
        self.dvd_page = 0

        header_frame = ctk.CTkFrame(self.content_frame)
        header_frame.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 12))
        header_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header_frame,
            text="DVDs",
            font=ctk.CTkFont(size=26, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        self.dvd_search_var = ctk.StringVar()
        self.dvd_search_var.trace_add("write", self._schedule_dvd_search)
        ctk.CTkEntry(
            header_frame,
            placeholder_text="Search DVDs by title or director...",
            textvariable=self.dvd_search_var,
        ).grid(row=0, column=1, sticky="ew", padx=(20, 0))

        self.dvds_frame, self.dvds_tree = self._create_treeview(["ID", "Title", "Director", "Status"])
        self.dvds_frame.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 8))
        self.content_frame.grid_rowconfigure(1, weight=1)

        page_frame = ctk.CTkFrame(self.content_frame)
        page_frame.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 16))
        page_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(page_frame, text="Previous", command=self._previous_dvd_page).grid(row=0, column=0, padx=(0, 10))
        self.dvd_page_label = ctk.CTkLabel(page_frame, text="Page 1 of 1")
        self.dvd_page_label.grid(row=0, column=1)
        ctk.CTkButton(page_frame, text="Next", command=self._next_dvd_page).grid(row=0, column=2, padx=(10, 0))

        ctk.CTkButton(
            self.content_frame,
            text="Borrow Selected DVD",
            command=self._borrow_selected_dvd,
        ).grid(row=3, column=0, sticky="w", padx=24, pady=(0, 20))

        self._refresh_dvds()

    def _schedule_dvd_search(self, *_) -> None:
        if self.dvd_search_job is not None:
            self.after_cancel(self.dvd_search_job)
        self.dvd_search_job = self.after(300, self._refresh_dvds)

    def _refresh_dvds(self) -> None:
        search = self.dvd_search_var.get().strip()
        total_dvds = self.library.count_dvds(search)
        page_count = max(1, (total_dvds + PAGE_SIZE - 1) // PAGE_SIZE)
        self.dvd_page = min(max(self.dvd_page, 0), page_count - 1)

        dvds = self.library.list_dvds(search, limit=PAGE_SIZE, offset=self.dvd_page * PAGE_SIZE)
        self.dvds_tree.delete(*self.dvds_tree.get_children())
        for dvd in dvds:
            status = "Borrowed" if dvd["is_borrowed"] else "Available"
            self.dvds_tree.insert(
                "",
                "end",
                values=(dvd["item_id"], dvd["title"], dvd["director"], status),
            )
        self.dvd_page_label.configure(text=f"Page {self.dvd_page + 1} of {page_count}")

    def _previous_dvd_page(self) -> None:
        if self.dvd_page > 0:
            self.dvd_page -= 1
            self._refresh_dvds()

    def _next_dvd_page(self) -> None:
        self.dvd_page += 1
        self._refresh_dvds()

    def _borrow_selected_dvd(self) -> None:
        selected = self.dvds_tree.selection()
        if not selected:
            self._log_message("[Error]: Select a DVD to borrow.")
            return
        item_id = self.dvds_tree.item(selected[0])["values"][0]
        success, message = self.library.borrow_item(self.active_user_id, item_id)
        self._log_message(message)
        self._refresh_dvds()
        if self.active_tab == "My Account":
            self.show_account_view()

    def show_account_view(self) -> None:
        self.active_tab = "My Account"
        self._clear_content()

        header = ctk.CTkLabel(
            self.content_frame,
            text="My Account",
            font=ctk.CTkFont(size=26, weight="bold"),
        )
        header.grid(row=0, column=0, sticky="w", padx=24, pady=(24, 12))

        self.account_frame, self.account_tree = self._create_treeview(["ID", "Title", "Type", "Status"])
        self.account_frame.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 8))
        self.content_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkButton(
            self.content_frame,
            text="Return Selected Item",
            command=self._return_selected_item,
        ).grid(row=2, column=0, sticky="w", padx=24, pady=(0, 20))

        self._refresh_account()

    def _refresh_account(self) -> None:
        self.account_tree.delete(*self.account_tree.get_children())
        items = self.library.borrowed_items_for_member(self.active_user_id)
        for item in items:
            self.account_tree.insert(
                "",
                "end",
                values=(item["item_id"], item["title"], item["item_type"], "Borrowed"),
            )

    def _return_selected_item(self) -> None:
        selected = self.account_tree.selection()
        if not selected:
            self._log_message("[Error]: Select an item to return.")
            return
        item_id = self.account_tree.item(selected[0])["values"][0]
        success, message = self.library.return_item(item_id)
        self._log_message(message)
        self._refresh_account()

    def show_admin_view(self) -> None:
        self.active_tab = "Admin"
        self._clear_content()

        header = ctk.CTkLabel(
            self.content_frame,
            text="Admin / Librarian",
            font=ctk.CTkFont(size=26, weight="bold"),
        )
        header.grid(row=0, column=0, sticky="w", padx=24, pady=(24, 12))

        form = ctk.CTkFrame(self.content_frame, fg_color="#111827")
        form.grid(row=1, column=0, sticky="nw", padx=24, pady=(0, 20))
        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form, text="New Item Type:").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        self.admin_item_type = ctk.CTkOptionMenu(form, values=["Book", "DVD"], width=180)
        self.admin_item_type.set("Book")
        self.admin_item_type.grid(row=0, column=1, padx=16, pady=(16, 8), sticky="w")

        ctk.CTkLabel(form, text="Item ID:").grid(row=1, column=0, sticky="w", padx=16, pady=8)
        self.admin_item_id = ctk.CTkEntry(form)
        self.admin_item_id.grid(row=1, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(form, text="Title:").grid(row=2, column=0, sticky="w", padx=16, pady=8)
        self.admin_item_title = ctk.CTkEntry(form)
        self.admin_item_title.grid(row=2, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(form, text="Author / Director:").grid(row=3, column=0, sticky="w", padx=16, pady=8)
        self.admin_item_extra = ctk.CTkEntry(form)
        self.admin_item_extra.grid(row=3, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkButton(form, text="Add Item", command=self._admin_add_item).grid(
            row=4, column=0, columnspan=2, padx=16, pady=20, sticky="ew"
        )

    def _admin_add_item(self) -> None:
        item_id = self.admin_item_id.get().strip()
        title = self.admin_item_title.get().strip()
        extra = self.admin_item_extra.get().strip()
        item_type = self.admin_item_type.get()

        if not item_id or not title or not extra:
            self._log_message("[Error]: Admin form requires all fields.")
            return

        if item_type == "Book":
            success, message = self.library.add_book(item_id, title, extra)
        else:
            success, message = self.library.add_dvd(item_id, title, extra)

        self._log_message(message)
        if success:
            self.admin_item_id.delete(0, "end")
            self.admin_item_title.delete(0, "end")
            self.admin_item_extra.delete(0, "end")
            self._refresh_current_view()

    def _refresh_current_view(self) -> None:
        if self.active_tab == "Dashboard":
            self.show_dashboard()
        elif self.active_tab == "Books":
            self.show_books_view()
        elif self.active_tab == "DVDs":
            self.show_dvds_view()
        elif self.active_tab == "My Account":
            self.show_account_view()
        elif self.active_tab == "Admin":
            self.show_admin_view()

    def _create_treeview(self, columns: list[str]) -> tuple[tk.Frame, ttk.Treeview]:
        wrapper = tk.Frame(self.content_frame, bg="#0f172a")
        wrapper.grid_columnconfigure(0, weight=1)
        tree = ttk.Treeview(wrapper, columns=columns, show="headings", selectmode="browse")
        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, anchor="w", width=180, minwidth=100)
        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")
        return wrapper, tree

    def _log_message(self, message: str) -> None:
        if not hasattr(self, "console"):
            return
        self.console.configure(state="normal")
        self.console.insert("end", message + "\n")
        self.console.see("end")
        self.console.configure(state="disabled")


if __name__ == "__main__":
    app = LibraryApp()
    app.mainloop()
