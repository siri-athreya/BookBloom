# BookBloom – Reading Tracker

BookBloom is a personal reading tracker for organising a bookshelf, monitoring reading progress and saving notes about books.

### Features
- Add books with title, author, genre and page count.
- Track books as Want to Read, Reading or Completed.
- Update current page and view reading progress.
- Rate books and save personal reading notes.
- Search by title, author or genre; filter by reading status.
- Delete books from the library.
- Save book records in a local SQLite database.

### Technologies Used
- Python and Flask
- SQLite
- HTML, CSS and JavaScript

### Run locally
1. Extract the ZIP and open the `BookBloom` folder in VS Code.
2. Create a virtual environment: `py -m venv .venv`
3. Activate it in PowerShell: `.venv\\Scripts\\Activate.ps1`
4. Install dependencies: `pip install -r requirements.txt`
5. Start the app: `py app.py`
6. Open `http://127.0.0.1:5000` in your browser.

The SQLite database is created automatically on first launch. Your library is stored locally on your computer. Flask's built-in server is for local development, not public production hosting.
