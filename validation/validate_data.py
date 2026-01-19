import pandas as pd
import logging
import re

# Configure logging to file and console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("docs/validation_log.txt"),
        logging.StreamHandler()
    ]
)

INPUT_PATH = "data/raw_jobs.csv"
OUTPUT_PATH = "data/cleaned_jobs.csv"

def validate_and_clean():
    """
    Validates the dataset and generates a cleaned version.
    """
    logging.info(f"Starting validation of {INPUT_PATH}")
    
    try:
        df = pd.read_csv(INPUT_PATH)
    except FileNotFoundError:
        logging.error("Input file not found.")
        return

    initial_count = len(df)
    logging.info(f"Initial record count: {initial_count}")
    
    # 1. Check for Nulls
    null_counts = df.isnull().sum()
    if null_counts.any():
        logging.warning("Found null values:")
        logging.warning(null_counts[null_counts > 0])
    
    # Drop rows with critical missing data (Title, URL)
    df_clean = df.dropna(subset=['job_title', 'source_url'])
    if len(df_clean) < initial_count:
        logging.info(f"Dropped {initial_count - len(df_clean)} rows due to missing critical fields.")
    
    # 2. Check for Duplicates
    # Check duplicate URLs
    duplicates = df_clean[df_clean.duplicated(subset=['source_url'], keep=False)]
    if not duplicates.empty:
        logging.warning(f"Found {len(duplicates)} duplicate URLs.")
        # Remove duplicates, keeping the first
        df_clean = df_clean.drop_duplicates(subset=['source_url'], keep='first')
        logging.info("Removed duplicate URLs.")
    
    # 3. Check Date Format
    # Expected YYYY-MM-DD
    date_pattern = re.compile(r'^\d{4}-\d{2}-\d{2}$')
    invalid_dates = df_clean[~df_clean['posted_date'].astype(str).str.match(date_pattern, na=False)]
    if not invalid_dates.empty:
        logging.warning(f"Found {len(invalid_dates)} records with invalid date format.")
        # Log IDs (or titles)
        for idx, row in invalid_dates.iterrows():
            logging.warning(f"Invalid date in record {idx}: {row['posted_date']}")
            
    # 4. Check for Residual Content in Description
    # We noticed "Location:" at the end of descriptions in manual QA.
    # We will log it and clean it.
    
    def clean_description(text):
        if not isinstance(text, str):
            return text
        # Remove "Location:..." and "Posted:..." at the end
        text = re.sub(r'Location:.*$', '', text, flags=re.DOTALL)
        text = re.sub(r'Posted:.*$', '', text, flags=re.DOTALL)
        return text.strip()

    dirty_descriptions = df_clean[df_clean['job_description'].str.contains("Location:", na=False)]
    if not dirty_descriptions.empty:
        logging.info(f"Found {len(dirty_descriptions)} descriptions containing 'Location:' string (likely scraping residue). Cleaning...")
        df_clean['job_description'] = df_clean['job_description'].apply(clean_description)
        
    # Save cleaned data
    df_clean.to_csv(OUTPUT_PATH, index=False)
    logging.info(f"Validation completed. Cleaned data saved to {OUTPUT_PATH}")
    logging.info(f"Final record count: {len(df_clean)}")

if __name__ == "__main__":
    validate_and_clean()
