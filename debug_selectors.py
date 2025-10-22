"""
Debug script to inspect LinkedIn profile DOM and find correct selectors.
"""

import json
import os
from playwright.sync_api import sync_playwright

# Get credentials from environment
USERNAME = os.getenv('LINKEDIN_EMAIL')
PASSWORD = os.getenv('LINKEDIN_PASSWORD')

def debug_profile():
    """Debug a LinkedIn profile to find correct selectors."""
    
    test_url = "https://www.linkedin.com/in/hasanunlukilinc/"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        # Login
        print("🔐 Logging in...")
        page.goto('https://www.linkedin.com/login')
        page.fill('#username', USERNAME)
        page.fill('#password', PASSWORD)
        page.click('button[type="submit"]')
        page.wait_for_load_state('networkidle')
        print("✓ Login successful!")
        
        # Visit profile
        print(f"🔍 Visiting {test_url}")
        page.goto(test_url, wait_until='domcontentloaded')
        page.wait_for_timeout(3000)
        
        # Save full HTML
        html = page.content()
        with open('debug_profile.html', 'w', encoding='utf-8') as f:
            f.write(html)
        print("💾 Saved HTML to debug_profile.html")
        
        # Test selectors
        print("\n" + "="*60)
        print("Testing Selectors")
        print("="*60)
        
        # Name selectors
        print("\n📝 NAME SELECTORS:")
        name_selectors = [
            'h1.text-heading-xlarge',
            'h1',
            '[data-test-id="top-card-profile-headline"] h1',
            'h1[data-test-id="top-card__headline"]',
            '.profile-headline',
            'h1[data-testid="top-card__headline"]',
            'div[data-testid="TopCard"] h1',
        ]
        for sel in name_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.inner_text().strip()
                    print(f"  ✓ {sel}: {text[:50]}")
                else:
                    print(f"  ✗ {sel}: NOT FOUND")
            except Exception as e:
                print(f"  ✗ {sel}: ERROR - {e}")
        
        # Title selectors
        print("\n💼 TITLE SELECTORS:")
        title_selectors = [
            'div.text-body-medium',
            '.pv-text-details__left-panel h2',
            '[data-test-id="top-card-profile-headline"] div',
            'div[data-testid="top-card__headline-subtitle"]',
            '.profile-section-headline',
            'h3[data-testid="top-card__headline-subtitle"]',
        ]
        for sel in title_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.inner_text().strip()
                    print(f"  ✓ {sel}: {text[:50]}")
                else:
                    print(f"  ✗ {sel}: NOT FOUND")
            except Exception as e:
                print(f"  ✗ {sel}: ERROR - {e}")
        
        # About selectors
        print("\n📄 ABOUT SELECTORS:")
        about_selectors = [
            '.pv-about__summary-text',
            '[data-test-id="about"] p',
            '.pv-shared-text-with-see-more__text',
            'div[data-testid="about-section"] span',
            '.profile-about-text',
            'span[aria-label*="About"]',
        ]
        for sel in about_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.inner_text().strip()[:100]
                    print(f"  ✓ {sel}: {text}...")
                else:
                    print(f"  ✗ {sel}: NOT FOUND")
            except Exception as e:
                print(f"  ✗ {sel}: ERROR - {e}")
        
        # Company selectors
        print("\n🏢 COMPANY SELECTORS:")
        company_selectors = [
            '.pv-text-details__company-name',
            '[data-test-id="top-card-current-company"] a',
            'div[data-testid="top-card__company-links"] a',
            '.profile-company-name',
            'a[data-testid="top-card__company-link"]',
        ]
        for sel in company_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.inner_text().strip()
                    print(f"  ✓ {sel}: {text[:50]}")
                else:
                    print(f"  ✗ {sel}: NOT FOUND")
            except Exception as e:
                print(f"  ✗ {sel}: ERROR - {e}")
        
        # Location selectors
        print("\n📍 LOCATION SELECTORS:")
        location_selectors = [
            '.pv-text-details__location',
            '[data-test-id="top-card-location"]',
            'div[data-testid="top-card__location"]',
            '.profile-location',
        ]
        for sel in location_selectors:
            try:
                elem = page.query_selector(sel)
                if elem:
                    text = elem.inner_text().strip()
                    print(f"  ✓ {sel}: {text[:50]}")
                else:
                    print(f"  ✗ {sel}: NOT FOUND")
            except Exception as e:
                print(f"  ✗ {sel}: ERROR - {e}")
        
        # Experience selectors
        print("\n💼 EXPERIENCE SELECTORS:")
        experience_selectors = [
            '.pv-entity__summary-info h3',
            '[data-testid="experience-section"] h3',
            'div[data-testid="experience-card"] h3',
            '.profile-experience-item',
        ]
        for sel in experience_selectors:
            try:
                elems = page.query_selector_all(sel)
                if elems:
                    print(f"  ✓ {sel}: {len(elems)} items found")
                    for i, elem in enumerate(elems[:2]):
                        text = elem.inner_text().strip()
                        print(f"    [{i+1}] {text[:50]}")
                else:
                    print(f"  ✗ {sel}: NOT FOUND")
            except Exception as e:
                print(f"  ✗ {sel}: ERROR - {e}")
        
        # Education selectors
        print("\n🎓 EDUCATION SELECTORS:")
        education_selectors = [
            '.pv-education-entity__school-name',
            '[data-testid="education-section"] div',
            'div[data-testid="education-card"] h3',
            '.profile-education-item',
        ]
        for sel in education_selectors:
            try:
                elems = page.query_selector_all(sel)
                if elems:
                    print(f"  ✓ {sel}: {len(elems)} items found")
                    for i, elem in enumerate(elems[:2]):
                        text = elem.inner_text().strip()
                        print(f"    [{i+1}] {text[:50]}")
                else:
                    print(f"  ✗ {sel}: NOT FOUND")
            except Exception as e:
                print(f"  ✗ {sel}: ERROR - {e}")
        
        print("\n" + "="*60)
        print("✓ Debug complete!")
        print("="*60)
        
        browser.close()


if __name__ == '__main__':
    if not USERNAME or not PASSWORD:
        print("❌ Error: LINKEDIN_EMAIL and LINKEDIN_PASSWORD environment variables not set")
        print("Set them with: export LINKEDIN_EMAIL='your-email' LINKEDIN_PASSWORD='your-password'")
    else:
        debug_profile()
