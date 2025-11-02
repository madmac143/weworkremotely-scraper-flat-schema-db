import sqlite3

def init_db():
    conn = sqlite3.connect("jobs.db")
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS jobs")

    cursor.execute("""
        CREATE TABLE jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            company TEXT,
            location TEXT,
            url TEXT UNIQUE,
            source TEXT,
            category TEXT,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def insert_job(job):
    conn = sqlite3.connect("jobs.db")
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT OR IGNORE INTO jobs (title, company, location, url, source, category)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            job.get("title"),
            job.get("company"),
            job.get("location"),
            job.get("url"),
            job.get("source"),
            job.get("category"),
        ))
        conn.commit()
    finally:
        conn.close()


def insert_jobs(jobs):
    if not jobs:
        return
    conn = sqlite3.connect("jobs.db")
    cursor = conn.cursor()
    try:
        cursor.executemany("""
            INSERT OR IGNORE INTO jobs (title, company, location, url, source, category)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (
                job.get("title"),
                job.get("company"),
                job.get("location"),
                job.get("url"),
                job.get("source"),
                job.get("category"),
            )
            for job in jobs
        ])
        conn.commit()
    finally:
        conn.close()