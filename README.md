# UAE Business Scraper

A Python-based tool for scraping business information from UAE cities. The scraper collects business details including:
- Business Names
- Phone Numbers
- Addresses
- Email Addresses (when available)

## Features
- GUI interface for easy operation
- Supports multiple UAE cities
- Customizable business categories
- Progress tracking
- CSV export
- Environment variable configuration

## Setup
1. Clone the repository
2. Create a `.env` file with your Google API key:
```
GOOGLE_API_KEY=your_api_key_here
```
3. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage
Run the scraper:
```bash
python uae_business_scraper.py
```

## Supported Cities
- Abu Dhabi
- Dubai
- Sharjah
- Ajman
- Umm Al Quwain
- Ras Al Khaimah
- Fujairah
- Al Ain
