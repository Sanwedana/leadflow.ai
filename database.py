
import sqlite3

DATABASE_NAME = "leads.db"


def create_database():
    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            query TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_lead(name, email, phone, query):
    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO leads (name, email, phone, query)
        VALUES (?, ?, ?, ?)
    """, (name, email, phone, query))

    connection.commit()
    connection.close()


def get_all_leads():
    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM leads ORDER BY id DESC")

    leads = cursor.fetchall()

    connection.close()

    return leads
