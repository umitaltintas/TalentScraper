"""
Quick selector test for a single profile
"""

import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

# Get credentials
USERNAME = os.getenv('LINKEDIN_EMAIL')
PASSWORD = os.getenv('LINKEDIN_PASSWORD')

if not USERNAME or not PASSWORD:
    print("❌ Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD")
    sys.exit(1)

test_url = "https://www.linkedin.com/in/hasanunlukilinc/"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.set_extra_http_headers({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    })
    
    # Login
    print("🔐 Logging in...")
    page.goto('https://www.linkedin.com/login')
    page.fill('#username', USERNAME)
    page.fill('#password', PASSWORD)
    page.click('button[type="submit"]')
    page.wait_for_load_state('networkidle')
    print("✓ Logged in")
    
    # Visit profile
    print(f"\n🔍 Visiting profile: {test_url}")
    page.goto(test_url, wait_until='domcontentloaded')
    page.wait_for_timeout(2000)
    page.evaluate('window.scrollBy(0, 1000)')
    page.wait_for_timeout(1000)
    
    print("\n" + "="*60)
    print("TESTING SELECTORS")
    print("="*60)
    
    # Test new selectors
    selectors_to_test = {
        'Name (h1)': 'h1',
        'Name (data-testid)': '[data-testid="top-card-profile-headline"] h1',
        'Title (data-testid)': 'div[data-testid="top-card-profile-headline"]',
        'About (span test-id)': 'span[data-test-id="about"]',
        'About (span)': '.pv-shared-text-with-see-more__text',
        'Company (testid link)': 'a[data-testid="top-card-link"]',
        'Company (span)': 'span[data-testid="top-card-company-link"]',
        'Location (testid)': 'span[data-testid="top-card-location"]',
        'Experiences (h3)': 'h3[data-testid="experience-card-title"]',
        'Educations (h3)': 'h3[data-testid="education-card-title"]',
    }
    
    for label, selector in selectors_to_test.items():
        try:
            elems = page.query_selector_all(selector)
            if elems:
                print(f"\n✓ {label}")
                print(f"  Selector: {selector}")
                print(f"  Count: {len(elems)}")
                for i, elem in enumerate(elems[:2]):
                    text = elem.inner_text().strip()
                    preview = text[:80] + "..." if len(text) > 80 else text
                    print(f"  [{i+1}] {preview}")
            else:
                print(f"\n✗ {label} - NOT FOUND")
                print(f"  Selector: {selector}")
        except Exception as e:
            print(f"\n✗ {label} - ERROR: {e}")
            print(f"  Selector: {selector}")
    
    # Save HTML for manual inspection
    html = page.content()
    Path('test_profile.html').write_text(html, encoding='utf-8')
    print("\n💾 HTML saved to test_profile.html")
    
    browser.close()
    print("\n✓ Done!")
