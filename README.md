# Web-Scraped Data QA System

A comprehensive system for scraping, storing, and validating job listing data, designed to demonstrate Data QA engineering practices.

## Project Structure
- `scraper/`: Scripts to scrape data from the web.
- `database/`: SQLite database management and persistence.
- `validation/`: Automated data quality checks and cleaning.
- `data/`: Stores raw/cleaned CSVs and the SQLite database.
- `docs/`: QA reports and checklists.

## Setup & Usage

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Scraper**
   ```bash
   python scraper/job_scraper.py
   ```
   *Generates `data/raw_jobs.csv` with 100 job listings.*

3. **Load Database**
   ```bash
   python database/db_manager.py
   ```
   *Loads data into `data/jobs.db`.*

4. **Run Validation**
   ```bash
   python validation/validate_data.py
   ```
   *Checks for errors and generates `data/cleaned_jobs.csv`.*

## QA Methodology
This project employs both manual and automated QA strategies. See `docs/data_qa_report.md` for findings and `docs/manual_qa_checklist.md` for the manual procedure.
