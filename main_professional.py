"""
LinkedIn Profile Scraper using Playwright
A professional web scraper for collecting LinkedIn profile information.

Author: LinkedIn Scraper Team
Version: 2.0.0
"""

import json
import csv
import os
import time
import logging
import random
from typing import List, Dict, Optional, Set
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum

from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext

# ==================== Configuration ====================

@dataclass
class Config:
    """Application configuration."""
    LOGIN_URL: str = 'https://www.linkedin.com/login'
    HOME_URL: str = 'https://www.linkedin.com'
    CSV_FILE: str = 'urls.csv'
    OUTPUT_FILE: str = 'profiles.json'
    PROCESSED_FILE: str = 'processed_urls.txt'
    TIMEOUT: int = 30000  # milliseconds
    PAGE_LOAD_TIMEOUT: int = 2000
    HEADLESS: bool = False
    MIN_DELAY: float = 3.0
    MAX_DELAY: float = 6.0
    MAX_RETRIES: int = 3
    LOG_DIR: str = 'logs'
    DEBUG: bool = False  # Set to True to enable debug logging for selectors


# ==================== Logging Setup ====================

def setup_logging(config: Config) -> logging.Logger:
    """
    Configure logging to file and console.
    
    Args:
        config: Application configuration
        
    Returns:
        Configured logger instance
    """
    log_dir = Path(config.LOG_DIR)
    log_dir.mkdir(exist_ok=True)
    
    logger = logging.getLogger('linkedin_scraper')
    logger.setLevel(logging.DEBUG)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # File handler
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    fh = logging.FileHandler(log_dir / f"scraper_{timestamp}.log")
    fh.setLevel(logging.DEBUG)
    
    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(ch)
    
    return logger


# ==================== Data Models ====================

@dataclass
class ProfileData:
    """LinkedIn profile data model."""
    name: str
    title: str
    url: str
    about: str = "N/A"
    company: str = "N/A"
    location: str = "N/A"
    experiences: List[str] = None
    educations: List[str] = None
    
    def __post_init__(self):
        if self.experiences is None:
            self.experiences = []
        if self.educations is None:
            self.educations = []
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


# ==================== File Operations ====================

class FileManager:
    """Manages file operations for the scraper."""
    
    def __init__(self, config: Config, logger: logging.Logger):
        self.config = config
        self.logger = logger
    
    def load_urls_from_csv(self) -> List[str]:
        """
        Load URLs from a CSV file.
        
        Returns:
            List of URLs
            
        Raises:
            FileNotFoundError: If CSV file doesn't exist
        """
        urls = []
        try:
            with open(self.config.CSV_FILE, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if row and row[0].strip():
                        urls.append(row[0].strip())
            
            self.logger.info(f"Loaded {len(urls)} URLs from {self.config.CSV_FILE}")
            return urls
            
        except FileNotFoundError:
            self.logger.error(f"CSV file not found: {self.config.CSV_FILE}")
            raise
        except Exception as e:
            self.logger.error(f"Error reading CSV file: {e}")
            raise
    
    def load_processed_urls(self) -> Set[str]:
        """
        Load previously processed URLs.
        
        Returns:
            Set of processed URLs
        """
        processed = set()
        try:
            if os.path.exists(self.config.PROCESSED_FILE):
                with open(self.config.PROCESSED_FILE, 'r', encoding='utf-8') as f:
                    processed = set(line.strip() for line in f if line.strip())
                
                self.logger.info(f"Loaded {len(processed)} previously processed URLs")
        except Exception as e:
            self.logger.warning(f"Error loading processed URLs: {e}")
        
        return processed
    
    def save_profiles(self, profiles: List[Dict]) -> None:
        """
        Save profiles to JSON file.
        
        Args:
            profiles: List of profile dictionaries
        """
        try:
            with open(self.config.OUTPUT_FILE, 'w', encoding='utf-8') as f:
                json.dump(profiles, f, ensure_ascii=False, indent=2)
            
            self.logger.debug(f"Saved {len(profiles)} profiles to {self.config.OUTPUT_FILE}")
        except Exception as e:
            self.logger.error(f"Error saving profiles: {e}")
            raise
    
    def mark_as_processed(self, url: str) -> None:
        """
        Mark URL as processed.
        
        Args:
            url: URL to mark
        """
        try:
            with open(self.config.PROCESSED_FILE, 'a', encoding='utf-8') as f:
                f.write(url + '\n')
        except Exception as e:
            self.logger.error(f"Error marking URL as processed: {e}")


# ==================== LinkedIn Scraper ====================

class LinkedInScraper:
    """Main LinkedIn scraper class."""
    
    def __init__(self, config: Config, logger: logging.Logger):
        self.config = config
        self.logger = logger
        self.file_manager = FileManager(config, logger)
    
    def login_with_retry(self, page: Page) -> bool:
        """
        Attempt to login to LinkedIn with retry logic.
        
        Args:
            page: Playwright page object
            
        Returns:
            True if login successful, False otherwise
        """
        username = os.getenv('LINKEDIN_EMAIL')
        password = os.getenv('LINKEDIN_PASSWORD')
        
        if not username or not password:
            self.logger.error("LinkedIn credentials not found in environment variables")
            self.logger.error("Please set LINKEDIN_EMAIL and LINKEDIN_PASSWORD")
            return False
        
        for attempt in range(1, self.config.MAX_RETRIES + 1):
            try:
                self.logger.info(f"Login attempt {attempt}/{self.config.MAX_RETRIES}")
                
                page.goto(self.config.LOGIN_URL, timeout=self.config.TIMEOUT)
                page.fill('#username', username, timeout=5000)
                page.fill('#password', password, timeout=5000)
                page.click('button[type="submit"]', timeout=5000)
                
                # Wait for successful login
                page.wait_for_load_state('domcontentloaded', timeout=self.config.TIMEOUT)

                # Check if logged in
                if any(keyword in page.url for keyword in ['feed', 'mynetwork', 'home']):
                    self.logger.info("✓ Login successful!")
                    return True
                
            except Exception as e:
                self.logger.warning(f"Login attempt {attempt} failed: {str(e)}")
                if attempt < self.config.MAX_RETRIES:
                    time.sleep(2 ** attempt)  # Exponential backoff
        
        return False
    
    def is_logged_in(self, page: Page) -> bool:
        """
        Check if user is already logged in.
        
        Args:
            page: Playwright page object
            
        Returns:
            True if logged in, False otherwise
        """
        try:
            page.goto(self.config.HOME_URL, timeout=self.config.TIMEOUT)
            page.wait_for_load_state('domcontentloaded', timeout=self.config.TIMEOUT)
            
            return any(keyword in page.url for keyword in ['feed', 'mynetwork', 'home'])
        except Exception as e:
            self.logger.debug(f"Error checking login status: {e}")
            return False
    
    def scrape_profile(self, page: Page, url: str) -> ProfileData:
        """
        Scrape a LinkedIn profile.
        
        Args:
            page: Playwright page object
            url: LinkedIn profile URL
            
        Returns:
            ProfileData object with scraped information
        """
        for attempt in range(1, self.config.MAX_RETRIES + 1):
            try:
                self.logger.debug(f"Scraping attempt {attempt}/{self.config.MAX_RETRIES}: {url}")
                
                page.goto(url, wait_until='domcontentloaded', timeout=self.config.TIMEOUT)
                page.wait_for_timeout(self.config.PAGE_LOAD_TIMEOUT)
                
                # Scroll to load dynamic content
                for _ in range(3):
                    page.evaluate('window.scrollBy(0, 500)')
                    page.wait_for_timeout(300)
                page.evaluate('window.scrollTo(0, 0)')  # Scroll back to top
                page.wait_for_timeout(500)
                
                # ===================== NAME =====================
                name = "N/A"
                try:
                    h1_elem = page.query_selector('h1')
                    if h1_elem:
                        name = h1_elem.inner_text().strip()
                except Exception as e:
                    self.logger.debug(f"Error extracting name: {e}")
                
                # ===================== TITLE/HEADLINE =====================
                title = "N/A"
                try:
                    # Look for headline text (usually "Student at X" or "Job Title at Company")
                    title_elem = page.query_selector('div.text-body-medium.break-words')
                    if title_elem:
                        title = title_elem.inner_text().strip()
                        if title and len(title) > 200:
                            title = title[:200]
                except Exception as e:
                    self.logger.debug(f"Error extracting title: {e}")
                
                # ===================== ABOUT =====================
                about = "N/A"
                try:
                    # About section uses RaqwvTOHJBSJPbXyjENbZyfqSgIRRyWBdFY class
                    about_containers = page.query_selector_all(
                        'div.RaqwvTOHJBSJPbXyjENbZyfqSgIRRyWBdFY'
                    )
                    for container in about_containers:
                        spans = container.query_selector_all('span')
                        for span in spans:
                            text = span.inner_text().strip()
                            if text and len(text) > 20:
                                about = text[:500]
                                break
                        if about != "N/A":
                            break
                except Exception as e:
                    self.logger.debug(f"Error extracting about: {e}")
                
                # ===================== LOCATION =====================
                location = "N/A"
                try:
                    # Location is in span with class text-body-small
                    loc_elem = page.query_selector('span.text-body-small.inline.t-black--light')
                    if loc_elem:
                        location = loc_elem.inner_text().strip()
                except Exception as e:
                    self.logger.debug(f"Error extracting location: {e}")
                
                # ===================== COMPANY =====================
                company = "N/A"
                try:
                    # Company is in experience section - look for job title spans
                    # Format: "Back End Developer" / "IBTECH A.S. · Stajyer"
                    exp_section = page.query_selector('#experience')
                    if exp_section:
                        # Find the first job title
                        title_spans = exp_section.query_selector_all(
                            'div.display-flex.align-items-center.mr1.hoverable-link-text.t-bold span'
                        )
                        if title_spans:
                            first_job = title_spans[0].inner_text().strip()
                            # Try to find company name in nearby elements
                            company_spans = exp_section.query_selector_all('span.t-14.t-normal')
                            for span in company_spans:
                                text = span.inner_text().strip()
                                if ' · ' in text and len(text) < 100:
                                    # Extract company name before " · "
                                    company = text.split(' · ')[0].strip()
                                    break
                except Exception as e:
                    self.logger.debug(f"Error extracting company: {e}")
                
                # ===================== EXPERIENCES =====================
                experiences = []
                try:
                    exp_section = page.query_selector('#experience')
                    if exp_section:
                        # In HTML: Back End Developer title is in a span inside a div
                        # Look for all h2/h3 elements within experience section first
                        exp_titles = exp_section.query_selector_all('span')
                        found_titles = set()
                        
                        for span in exp_titles:
                            try:
                                text = span.inner_text().strip()
                                # Filter out common aria labels and empty texts
                                if (text and 
                                    len(text) > 3 and 
                                    len(text) < 100 and
                                    text not in found_titles and
                                    '<!--' not in text and
                                    'Deneyim' not in text and
                                    '·' not in text):  # Avoid company info
                                    
                                    found_titles.add(text)
                                    experiences.append(text)
                                    
                                    if len(experiences) >= 3:
                                        break
                            except:
                                continue
                except Exception as e:
                    self.logger.debug(f"Error extracting experiences: {e}")
                
                # ===================== EDUCATIONS =====================
                educations = []
                try:
                    edu_section = page.query_selector('#education')
                    if edu_section:
                        # School names are in spans
                        edu_items = edu_section.query_selector_all('span')
                        found_schools = set()
                        
                        for span in edu_items:
                            try:
                                text = span.inner_text().strip()
                                # Filter for school names
                                if (text and 
                                    len(text) > 3 and 
                                    len(text) < 150 and
                                    text not in found_schools and
                                    'Eğitim' not in text and
                                    '<!--' not in text and
                                    '·' not in text):  # Avoid metadata
                                    
                                    found_schools.add(text)
                                    educations.append(text)
                                    
                                    if len(educations) >= 3:
                                        break
                            except:
                                continue
                except Exception as e:
                    self.logger.debug(f"Error extracting educations: {e}")
                
                profile = ProfileData(
                    name=name,
                    title=title,
                    url=url,
                    about=about,
                    company=company,
                    location=location,
                    experiences=experiences,
                    educations=educations
                )
                
                self.logger.info(f"✓ Successfully scraped: {name} ({title})")
                return profile
                
            except Exception as e:
                self.logger.warning(f"Scrape attempt {attempt} failed for {url}: {str(e)}")
                if attempt < self.config.MAX_RETRIES:
                    time.sleep(1)
        
        # Return error profile
        return ProfileData(
            name="Error",
            title="Error",
            url=url,
            about="Scraping failed"
        )
    
    def run(self) -> None:
        """Main scraping workflow."""
        try:
            # Load URLs
            urls = self.file_manager.load_urls_from_csv()
            processed = self.file_manager.load_processed_urls()
            
            if not urls:
                self.logger.warning("No URLs to process")
                return
            
            results = []
            
            with sync_playwright() as p:
                # Launch browser
                browser = p.chromium.launch(headless=self.config.HEADLESS)
                page = browser.new_page()
                
                # Set user agent
                page.set_extra_http_headers({
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                })
                
                # Login
                self.logger.info("Starting LinkedIn login process...")
                if not self.is_logged_in(page):
                    if not self.login_with_retry(page):
                        self.logger.error("Failed to login to LinkedIn")
                        browser.close()
                        return
                
                # Scrape profiles
                total_urls = len(urls)
                for idx, url in enumerate(urls, 1):
                    if url in processed:
                        self.logger.info(f"[{idx}/{total_urls}] Skipping (already processed): {url}")
                        continue
                    
                    self.logger.info(f"[{idx}/{total_urls}] Processing: {url}")
                    
                    # Scrape profile
                    profile = self.scrape_profile(page, url)
                    results.append(profile.to_dict())
                    
                    # Save progress
                    self.file_manager.save_profiles(results)
                    
                    # Mark as processed if successful
                    if profile.name != "Error":
                        self.file_manager.mark_as_processed(url)
                        processed.add(url)
                    
                    # Rate limiting
                    if idx < total_urls:
                        delay = random.uniform(self.config.MIN_DELAY, self.config.MAX_DELAY)
                        self.logger.debug(f"Waiting {delay:.1f} seconds before next request...")
                        time.sleep(delay)
                
                browser.close()
            
            # Final report
            self.logger.info("=" * 60)
            self.logger.info(f"Scraping completed!")
            self.logger.info(f"Total profiles scraped: {len(results)}")
            self.logger.info(f"Results saved to: {self.config.OUTPUT_FILE}")
            self.logger.info("=" * 60)
            
        except Exception as e:
            self.logger.error(f"Fatal error in scraper: {str(e)}", exc_info=True)
            raise


# ==================== Main ====================

def main():
    """Entry point for the scraper."""
    # Initialize configuration
    config = Config()
    
    # Setup logging
    logger = setup_logging(config)
    
    logger.info("=" * 60)
    logger.info("LinkedIn Profile Scraper v2.0.0")
    logger.info("=" * 60)
    
    # Run scraper
    scraper = LinkedInScraper(config, logger)
    scraper.run()


if __name__ == '__main__':
    main()
