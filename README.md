# Library Management System

A desktop portfolio application built with `customtkinter`, SQLite, and real public datasets.

## Project Overview

This project is a high-performance library management system designed for real-world scale:

- `LibraryItem` abstract base class
- `Book` and `DVD` subclasses with SQL-backed behavior
- `User` abstract base class
- `Member` and `Librarian` subclasses
- `LibrarySystem` orchestrating business logic and DAO calls
- Paginated SQL queries to support 20,000 real items without UI lag

## Files

- `library_core.py` - core OOP domain logic and DAO wrappers
- `database.py` - SQLite DAO with indexed full-text search and pagination
- `seed_db.py` - real-data seeding script using public book and movie datasets
- `app.py` - responsive CustomTkinter GUI with `ttk.Treeview` pagination
- `requirements.txt` - project dependencies

## Requirements

- Python 3.10+
- `customtkinter`
- `requests`

## Setup

1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## GitHub Ready Cleanup

This repository is configured for GitHub by excluding generated artifacts and local environment files.

- `.gitignore` excludes `library.db`, `__pycache__/`, `.venv/`, editor folders, and common OS files.
- Do not commit `library.db` or any generated cache files.
- Keep only source code and dataset CSV files in the repo.

## Seed the Database

The seeder uses the repository's primary local dataset files and inserts 500 books plus 500 DVDs in batch transactions.

- `real_books_500.csv` is the primary book dataset.
- `real_movies_500.csv` is the primary movie dataset.

```powershell
python seed_db.py
```

## Run the App

```powershell
python app.py
```

## Managing the Library System as a Librarian

Use the **Librarian** role in the app to manage inventory and assist members.

1. Launch the app with `python app.py`.
2. Click **Login as Librarian** in the sidebar.
3. Use the **Books** and **DVDs** tabs to search inventory by title, author, or director.
4. Select an item and click **Borrow Selected Book** or **Borrow Selected DVD** to check it out.
5. Use **My Account** to view and return items borrowed by the current user.
6. Use the **Admin / Librarian** tab to add new books or DVDs to the system:
   - Choose `Book` or `DVD`.
   - Provide a unique `Item ID`.
   - Enter the title and author/director.
   - Click **Add Item** to save.

## Notes

- Database indexes on title and author/director make search fast.
- The GUI shows only 50 rows per page and uses debounced search.
- SQL queries are logged to the bottom console panel for traceability.
- `seed_db.py` uses `executemany` and transaction batching.
