import sqlite3
import pandas as pd
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

DB_PATH = "data/jobs.db"
CSV_PATH = "data/raw_jobs.csv"

def init_db():
    """
    Initializes the SQLite database with the jobs table.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_title TEXT NOT NULL,
            company_name TEXT NOT NULL,
            location TEXT,
            posted_date TEXT,
            job_description TEXT,
            source_url TEXT UNIQUE,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        cursor.execute(create_table_sql)
        conn.commit()
        logging.info("Database initialized successfully.")
        return conn
    except Exception as e:
        logging.error(f"Error initializing database: {e}")
        return None

def load_data_to_db(conn):
    """
    Loads data from CSV to SQLite.
    """
    try:
        df = pd.read_csv(CSV_PATH)
        logging.info(f"Loaded {len(df)} records from {CSV_PATH}")
        
        cursor = conn.cursor()
        
        # We use INSERT OR IGNORE to handle potential duplicates if run multiple times
        insert_sql = """
        INSERT OR IGNORE INTO jobs (job_title, company_name, location, posted_date, job_description, source_url)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        
        for _, row in df.iterrows():
            cursor.execute(insert_sql, (
                row['job_title'],
                row['company_name'],
                row['location'],
                row['posted_date'],
                row['job_description'],
                row['source_url']
            ))
            
        conn.commit()
        logging.info("Data loaded into database successfully.")
        
    except Exception as e:
        logging.error(f"Error loading data to database: {e}")

def verify_data(conn):
    """
    Verifies that data exists in the database.
    """
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM jobs")
    count = cursor.fetchone()[0]
    logging.info(f"Total records in database: {count}")

if __name__ == "__main__":
    conn = init_db()
    if conn:
        load_data_to_db(conn)
        verify_data(conn)
        conn.close()
