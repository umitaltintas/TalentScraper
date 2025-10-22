import json
import csv
import os
from linkedin_scraper import Person, actions
from selenium import webdriver

# Login credentials - Replace with your actual credentials
USERNAME = ''
PASSWORD = ''

# Load URLs from CSV file
urls = []
with open('urls.csv', 'r') as f:
    reader = csv.reader(f)
    for row in reader:
        if row:
            urls.append(row[0].strip())

def main():
    # Load processed URLs
    processed_file = 'processed_urls.txt'
    processed = set()
    if os.path.exists(processed_file):
        with open(processed_file, 'r') as f:
            processed = set(line.strip() for line in f)
    
    # Set up Selenium driver
    driver = webdriver.Chrome()  # Ensure chromedriver is in PATH or specify path
    
    # Login to LinkedIn
    actions.login(driver, USERNAME, PASSWORD)
    
    # Check if login was successful
    if 'feed' not in driver.current_url and 'mynetwork' not in driver.current_url:
        print('Login failed. Current URL:', driver.current_url)
        driver.quit()
        return
    
    print('Login successful!')
    
    results = []
    for url in urls:
        if url in processed:
            print(f"Skipping {url}, already processed")
            continue
        try:
            print(f"Scraping {url}")
            person = Person(url, driver=driver, scrape=True)
            person.scrape()
            
            # Extract basic info
            data = {
                'name': person.name,
                'title': person.job_title,
                'url': url,
                'about': person.about,
                'company': person.company,
                'experiences': [str(exp) for exp in person.experiences[:3]],  # Limit to first 3
                'educations': [str(edu) for edu in person.educations[:3]],
                'interests': [str(interest) for interest in person.interests[:5]]
            }
            results.append(data)
            # Save after each scrape
            with open('profiles.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=4)
            # Mark as processed if successful
            if data['name'] != 'Error':
                with open(processed_file, 'a') as f:
                    f.write(url + '\n')
                processed.add(url)
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            results.append({'name': 'Error', 'title': 'Error', 'url': url, 'about': '', 'company': '', 'experiences': [], 'educations': [], 'interests': []})
            # Save even on error
            with open('profiles.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=4)
    
    driver.quit()
    
    print('Scraping completed. Results saved to profiles.json')

if __name__ == '__main__':
    main()