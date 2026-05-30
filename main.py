from fastmcp import FastMCP
import sqlite3
import os

mcp = FastMCP("expense-tracker")
DB_PATH = os.path.join(os.path.dirname(__file__), "expense-tracker.db")
CATEGORY_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                description TEXT DEFAULT ''
            )
        """)

init_db()

@mcp.tool()
def add_expense(date: str, amount: float, category: str, subcategory: str, description: str):
    '''Add a new expense to the database'''
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO expenses (date, amount, category, subcategory, description)
            VALUES (?, ?, ?, ?, ?)
        """, (date, amount, category, subcategory, description))
    return f"Expense of {amount} added under {category} on {date}."

@mcp.tool()
def list_expenses(start_date: str, end_date: str):
    '''List all expenses between two dates (format: YYYY-MM-DD)'''
    with sqlite3.connect(DB_PATH) as conn:
        curr = conn.execute(
            "SELECT id, date, amount, category, subcategory, description "
            "FROM expenses "
            "WHERE date BETWEEN ? AND ? "
            "ORDER BY date ASC",
            (start_date, end_date)
        )
        col = [d[0] for d in curr.description]
        return [dict(zip(col, row)) for row in curr.fetchall()]

@mcp.resource("resource://expenses/categories")
def category():
    '''Get the list of categories and subcategories'''
    with open(CATEGORY_PATH, "r", encoding="utf-8") as f:
        return f.read()

if __name__ == "__main__":
    # for local server
    #mcp.run()

    # for remote server
    mcp.run(transport="http", host="0.0.0.0", port=8000)