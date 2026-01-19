import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

BASE_URL = "https://realpython.github.io/fake-jobs/"

def get_job_description(url):
    """
    Fetches the job description from the detail page.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        # The description is usually in a content div or similar.
        # inspecting the structure for detail page would be ideal, 
        # but for this site, it's often in a <div class="content"> under the title.
        # We'll grab the text from the main content area.
        content_div = soup.find("div", class_="content")
        if content_div:
            return content_div.get_text(strip=True)
        return ""
    except Exception as e:
        logging.error(f"Error fetching description from {url}: {e}")
        return None

def scrape_jobs():
    """
    Scrapes job listings from the main page and detail pages.
    """
    logging.info(f"Starting scrape of {BASE_URL}")
    try:
        response = requests.get(BASE_URL)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        
        results_container = soup.find(id="ResultsContainer")
        job_cards = results_container.find_all("div", class_="card-content")
        
        jobs = []
        
        for card in job_cards:
            title_elem = card.find("h2", class_="title")
            company_elem = card.find("h3", class_="company")
            location_elem = card.find("p", class_="location")
            date_elem = card.find("time")
            
            # Find the Apply link
            footer_links = card.find_parent("div", class_="card").find("footer").find_all("a")
            apply_link = None
            for link in footer_links:
                if "Apply" in link.text:
                    apply_link = link["href"]
                    break
            
            job_data = {
                "job_title": title_elem.text.strip() if title_elem else None,
                "company_name": company_elem.text.strip() if company_elem else None,
                "location": location_elem.text.strip() if location_elem else None,
                "posted_date": date_elem["datetime"] if date_elem else None,
                "source_url": apply_link
            }
            
            # Fetch description
            if apply_link:
                # Handle relative URLs if any (though these seem absolute usually, or we need to check)
                # The site uses absolute or relative? Let's assume standard behavior. 
                # Actually, checking the curl output, the links might be 'https://...' or relative.
                # The chunks showed "https://realpython.github.io/fake-jobs/jobs/..." so they are absolute.
                description = get_job_description(apply_link)
                job_data["job_description"] = description
            else:
                job_data["job_description"] = None
            
            jobs.append(job_data)
            logging.info(f"Scraped: {job_data['job_title']}")
            
            # Be polite
            # time.sleep(0.1) 
            
        return jobs
        
    except Exception as e:
        logging.error(f"Error during scraping: {e}")
        return []

if __name__ == "__main__":
    jobs = scrape_jobs()
    if jobs:
        df = pd.DataFrame(jobs)
        output_path = "data/raw_jobs.csv"
        df.to_csv(output_path, index=False)
        logging.info(f"Scraping completed. {len(jobs)} jobs saved to {output_path}")
    else:
        logging.warning("No jobs scraped.")
