from playwright.sync_api import sync_playwright
import time
import json
import csv
import os
import random

# Login credentials from environment variables
USERNAME = ""
PASSWORD = ""

# Load URLs from CSV file
urls = []
with open('urls.csv', 'r') as f:
    reader = csv.reader(f)
    for row in reader:
        if row:
            urls.append(row[0].strip())

def login_with_retry(page, max_retries=3):
    for attempt in range(max_retries):
        try:
            page.goto('https://www.linkedin.com/login')
            page.fill('#username', USERNAME)  # Revert to old selector
            page.fill('#password', PASSWORD)  # Revert to old selector
            page.click('[type="submit"]')  # Revert to old submit
            page.wait_for_load_state('networkidle')
            if 'feed' in page.url or 'mynetwork' in page.url or 'home' in page.url:
                print('Login successful!')
                return True
        except Exception as e:
            print(f"Login attempt {attempt + 1} failed: {e}")
        time.sleep(2)
    return False

def scrape_profile(page, url, max_retries=2):
    for attempt in range(max_retries):
        try:
            page.goto(url, wait_until='domcontentloaded')  # Use domcontentloaded for faster load
            page.wait_for_timeout(2000)  # Additional wait for dynamic content
            
            # Scrape basic profile information
            name_selectors = ['h1.text-heading-xlarge', 'h1']
            title_selectors = ['div.text-body-medium', '.pv-text-details__left-panel h2']
            skills_selectors = ['.pv-skill-category-entity__name-text', '.pv-skill-entity__skill-name']
            
            name = None
            for sel in name_selectors:
                elem = page.query_selector(sel)
                if elem:
                    name = elem.inner_text().strip()
                    break
            name = name or 'N/A'
            
            title = None
            for sel in title_selectors:
                elem = page.query_selector(sel)
                if elem:
                    title = elem.inner_text().strip()
                    break
            title = title or 'N/A'
            
            # Scrape skills
            skills = []
            for sel in skills_selectors:
                elements = page.query_selector_all(sel)
                if elements:
                    skills = [elem.inner_text().strip() for elem in elements[:5]]
                    break
            
            return {
                'name': name,
                'title': title,
                'url': url,
                'skills': skills
            }
        except Exception as e:
            print(f"Scrape attempt {attempt + 1} for {url} failed: {e}")
            time.sleep(1)
    return {'name': 'Error', 'title': 'Error', 'url': url, 'skills': []}

def main():
    # Load processed URLs
    processed_file = 'processed_urls.txt'
    processed = set()
    if os.path.exists(processed_file):
        with open(processed_file, 'r') as f:
            processed = set(line.strip() for line in f)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # Set to True for production
        page = browser.new_page()
        page.set_extra_http_headers({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        })
        
        # Check if already logged in
        page.goto('https://www.linkedin.com')
        page.wait_for_load_state('domcontentloaded')
        if 'feed' in page.url or 'mynetwork' in page.url or 'home' in page.url:
            print('Already logged in!')
        else:
            # Login with retry
            if not login_with_retry(page):
                print('Login failed after retries.')
                browser.close()
                return
        
        results = []
        for url in urls:
            if url in processed:
                print(f"Skipping {url}, already processed")
                continue
            print(f"Scraping {url}")
            data = scrape_profile(page, url)
            results.append(data)
            # Save after each scrape
            with open('profiles.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=4)
            # Mark as processed if successful
            if data['name'] != 'Error':
                with open(processed_file, 'a') as f:
                    f.write(url + '\n')
                processed.add(url)
            # Random delay to avoid rate limiting
            time.sleep(random.uniform(3, 6))
        
        browser.close()
        
        print('Scraping completed. Results saved to profiles.json')

if __name__ == '__main__':
    main()