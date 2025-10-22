# TalentScraper

A professional-grade LinkedIn profile scraper with two implementation options: Playwright (modern) and Selenium (traditional). Extract professional data efficiently while respecting rate limits and LinkedIn's policies.

## ⚠️ Disclaimer

Scraping LinkedIn profiles may violate LinkedIn's Terms of Service. Use at your own risk and ensure you comply with all applicable laws and regulations. See [HiQ VS LinkedIn case](https://www.eeoc.gov/hiq-vs-linkedin) for legal precedent on public profile scraping.

## 🎯 Features

- **Two Implementations**: Choose between Playwright (modern) or Selenium (traditional)
- **Robust Error Handling**: Retry logic with exponential backoff
- **Comprehensive Logging**: File and console logging with debug information
- **Progress Tracking**: Automatically skips previously processed URLs
- **Rate Limiting**: Configurable delays to respect server resources
- **Type Hints**: Full type annotations for code clarity
- **Environment Variables**: Secure credential management

## 📋 Requirements

- Python 3.8+
- All dependencies specified in `requirements.txt`

## 🚀 Installation

1. **Clone the repository** (if using git)
   ```bash
   git clone <repository-url>
   cd linkedin-scraper
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   playwright install  # For Playwright version only
   ```

4. **Setup environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your LinkedIn credentials
   export $(cat .env | xargs)
   ```

5. **Add LinkedIn URLs**
   ```bash
   # Add LinkedIn profile URLs to urls.csv (one per line)
   echo "https://www.linkedin.com/in/your-profile-url" >> urls.csv
   ```

## 📖 Usage

### Playwright Version (Recommended)
```bash
source venv/bin/activate
python main_professional.py
```

### Selenium Version
```bash
export CHROMEDRIVER=/path/to/chromedriver
source venv/bin/activate
python main_selenium.py
```

## 📁 Project Structure

```
TalentScraper/
├── main_professional.py      # Professional Playwright version (recommended)
├── main_selenium.py          # Selenium version (legacy)
├── main.py                   # Original Playwright version
├── urls.csv                  # LinkedIn profile URLs
├── profiles.json             # Scraped results
├── processed_urls.txt        # Processed URLs tracker
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variables template
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## 🛠️ Configuration

Edit the `Config` class in `main_professional.py` to customize:

```python
@dataclass
class Config:
    HEADLESS: bool = False          # Run browser in headless mode
    MIN_DELAY: float = 3.0          # Minimum delay between requests
    MAX_DELAY: float = 6.0          # Maximum delay between requests
    MAX_RETRIES: int = 3            # Maximum retry attempts
    TIMEOUT: int = 30000            # Request timeout in ms
```

## 📊 Output Format

Results are saved to `profiles.json`:

```json
[
  {
    "name": "John Doe",
    "title": "Software Engineer",
    "url": "https://www.linkedin.com/in/john-doe",
    "about": "Passionate software developer...",
    "company": "Tech Company Inc",
    "location": "San Francisco, CA",
    "experiences": ["Senior Developer at Company X", ...],
    "educations": ["BS Computer Science at MIT", ...]
  }
]
```

## 📝 Logging

Logs are automatically saved to the `logs/` directory with timestamps:
```
logs/
├── scraper_20240101_120000.log
├── scraper_20240101_130000.log
└── ...
```

## ⚠️ Troubleshooting

### Login Failed
- Verify credentials in `.env` file
- Check if 2FA is enabled on your LinkedIn account
- LinkedIn may have updated selectors - inspect page elements

### Timeout Errors
- Increase `TIMEOUT` value in Config
- Check your internet connection
- LinkedIn servers may be busy - retry later

### Missing Browser
```bash
# For Playwright
playwright install chromium

# For Selenium
# Download from https://chromedriver.chromium.org/
```

## 🔐 Security Notes

- Never commit `.env` file to version control
- Use environment variables, not hardcoded credentials
- Consider using service accounts or tokens for production
- Rotate credentials periodically
- Run in a container/VPN for additional privacy

## 📄 License

This project is provided as-is. Ensure compliance with LinkedIn's Terms of Service and applicable laws.

## 🤝 Contributing

Contributions are welcome! Please ensure:
- Code follows PEP 8 style guide
- Type hints are included
- Docstrings are comprehensive
- Tests pass before submitting PR
- Comply with LinkedIn's Terms of Service

## 📚 Resources

- [LinkedIn Official](https://www.linkedin.com)
- [Playwright Documentation](https://playwright.dev)
- [Selenium Documentation](https://selenium-python.readthedocs.io)
- [linkedin-scraper Package](https://pypi.org/project/linkedin-scraper/)