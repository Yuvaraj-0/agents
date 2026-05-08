"""Web Scraping Service using ScraperAPI"""

import re
import os
import requests
from typing import List, Dict
from dotenv import load_dotenv
import asyncio

load_dotenv()


class ScraperService:
    """Service for scraping business emails using ScraperAPI"""
    
    def __init__(self):
        self.api_key = os.getenv("SCRAPERAPI_KEY")
        self.base_url = "https://api.scraperapi.com"
        
        if not self.api_key:
            print("⚠️ WARNING: SCRAPERAPI_KEY not found in .env file")
            print("   Using sample data instead. Get free key from scraperapi.com")
    
    def _scrape_google_search(self, query: str) -> str:
        """
        Scrape Google search results using ScraperAPI
        
        Args:
            query: Search query string
        
        Returns:
            HTML content of search results
        """
        params = {
            'api_key': self.api_key,
            'url': f'https://www.google.com/search?q={query}&num=20',
            'render': 'true',  # Renders JavaScript
            'country_code': 'us',  # US results
            'device_type': 'desktop'
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"❌ ScraperAPI error: {e}")
            return ""
    
    def _extract_emails(self, html: str) -> List[str]:
        """Extract email addresses from HTML text"""
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = re.findall(email_pattern, html)
        # Remove duplicates and filter out common false positives
        valid_emails = []
        seen = set()
        
        for email in emails:
            if email not in seen and '@' in email:
                # Filter out common fake/noise emails
                if not any(x in email.lower() for x in ['example.com', 'test.com', 'domain.com']):
                    seen.add(email)
                    valid_emails.append(email)
        
        return valid_emails
    
    def _extract_shop_name(self, email: str, html_context: str = "") -> str:
        """Extract shop/business name from email or context"""
        # Get domain part
        domain = email.split('@')[1] if '@' in email else ""
        
        # Common email patterns
        patterns = {
            'contact@': 'contact',
            'info@': 'info',
            'sales@': 'sales',
            'support@': 'support',
            'hello@': 'hello'
        }
        
        shop_name = domain.replace('.com', '').replace('.co.uk', '').replace('.org', '')
        
        # Try to find business name in HTML context
        if html_context:
            # Look for business names in title or headings
            title_match = re.search(r'<title>(.*?)</title>', html_context, re.IGNORECASE)
            if title_match:
                title = title_match.group(1)
                # Clean up title
                title = re.sub(r'\s*[-|]\s*.*$', '', title)  # Remove suffixes
                if len(title) < 50 and not title.startswith('http'):
                    shop_name = title.strip()
        
        return shop_name.title()
    
    async def scrape_category(self, category: str) -> List[Dict]:
        """
        Scrape business emails based on category using ScraperAPI
        
        Args:
            category: Business category (electronics, clothing, etc.)
        
        Returns:
            List of dicts with email, shop_name, source
        """
        # If no API key, return sample data
        if not self.api_key:
            print("⚠️ No ScraperAPI key found. Using sample data.")
            return self._get_sample_data(category)
        
        print(f"🔍 Scraping '{category}' using ScraperAPI...")
        
        # Build search queries for the category
        search_queries = [
            f"{category} stores contact email",
            f"{category} shops info@",
            f"{category} business email",
            f"list of {category} stores email"
        ]
        
        all_emails = []
        seen_emails = set()
        
        for query in search_queries[:3]:  # Limit to 3 queries
            print(f"   Searching: {query}")
            html = self._scrape_google_search(query)
            
            if html:
                emails = self._extract_emails(html)
                
                for email in emails:
                    if email not in seen_emails:
                        seen_emails.add(email)
                        shop_name = self._extract_shop_name(email, html)
                        all_emails.append({
                            'email': email,
                            'shop_name': shop_name,
                            'source': 'scraperapi',
                            'category': category
                        })
            else:
                print(f"   ⚠️ No results for: {query}")
        
        print(f"📧 Found {len(all_emails)} unique emails")
        
        # If no results, return sample data for testing
        if not all_emails:
            print("⚠️ No emails found. Using sample data for testing.")
            return self._get_sample_data(category)
        
        return all_emails[:15]  # Return up to 15 emails
    
    def _get_sample_data(self, category: str) -> List[Dict]:
        """Fallback sample data for testing when API fails"""
        sample_emails = {
            'electronics': [
                {'email': 'contact@bestbuy.com', 'shop_name': 'Best Buy', 'source': 'sample'},
                {'email': 'info@microcenter.com', 'shop_name': 'Micro Center', 'source': 'sample'},
                {'email': 'sales@newegg.com', 'shop_name': 'Newegg', 'source': 'sample'},
            ],
            'clothing': [
                {'email': 'support@zara.com', 'shop_name': 'Zara', 'source': 'sample'},
                {'email': 'customerservice@hm.com', 'shop_name': 'H&M', 'source': 'sample'},
            ],
            'grocery': [
                {'email': 'contact@walmart.com', 'shop_name': 'Walmart', 'source': 'sample'},
                {'email': 'help@target.com', 'shop_name': 'Target', 'source': 'sample'},
            ],
            'restaurant': [
                {'email': 'info@dominos.com', 'shop_name': "Domino's Pizza", 'source': 'sample'},
                {'email': 'contact@mcdonalds.com', 'shop_name': "McDonald's", 'source': 'sample'},
            ]
        }
        
        return sample_emails.get(category, [
            {'email': f'shop1@{category}.com', 'shop_name': f'{category.title()} Shop 1', 'source': 'sample'},
            {'email': f'shop2@{category}.com', 'shop_name': f'{category.title()} Shop 2', 'source': 'sample'},
            {'email': f'shop3@{category}.com', 'shop_name': f'{category.title()} Shop 3', 'source': 'sample'},
        ])
# Add at the bottom of your file:
async def main():
    """Main function to run scraper with logging"""
    scraper_service = ScraperService()
    
    # Test categories
    categories = ['electronics', 'clothing']
    
    for category in categories:
        print(f"\n{'='*60}")
        print(f"🎯 STARTING SCRAPE FOR: {category.upper()}")
        print(f"{'='*60}")
        
        # Scrape the category
        results = await scraper_service.scrape_category(category)
        
        # Log the scraped data
        print(f"\n📋 SCRAPED RESULTS FOR {category.upper()}:")
        for idx, item in enumerate(results, 1):
            print(f"  {idx}. {item['shop_name']:30} -> {item['email']}")
        
        print(f"\n✅ Total {len(results)} emails scraped from {category}")
        print("-"*60)

# Run the scraper
if __name__ == "__main__":
    asyncio.run(main())

scraper_service = ScraperService()