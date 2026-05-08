"""Campaign Orchestration Service - Coordinates AI, Scraper, and Email"""

from typing import List, Dict
from .ai_service import ai_service
from .scraper_service import scraper_service
from .gmail_service import send_bulk_emails


class CampaignService:
    """Orchestrates the entire email campaign flow"""
    
    async def run_campaign(self, campaign: Dict) -> Dict:
        """
        Run complete email campaign
        
        Flow:
        1. Scrape emails based on category
        2. Clean data using AI
        3. Personalize emails using AI
        4. Send via Gmail API
        
        Args:
            campaign: Dict with 'subject', 'body', 'category'
        
        Returns:
            Campaign results
        """
        # Step 1: Scrape emails
        print(f"🔍 Scraping emails for category: {campaign['category']}")
        scraped_data = await scraper_service.scrape_category(campaign['category'])
        
        if not scraped_data:
            return {
                "success": False,
                "error": "No emails found for this category",
                "total": 0,
                "sent": 0,
                "failed": 0
            }
        
        print(f"📧 Found {len(scraped_data)} potential leads")
        
        # Step 2: Clean data with AI
        print("🧹 Cleaning and extracting shop names with AI...")
        cleaned_emails = ai_service.clean_scraped_data(scraped_data)
        
        if not cleaned_emails:
            return {
                "success": False,
                "error": "No valid emails after AI cleaning",
                "total": 0,
                "sent": 0,
                "failed": 0
            }
        
        print(f"✅ Cleaned {len(cleaned_emails)} valid emails")
        
        # Step 3: Personalize emails
        print("✍️ Personalizing emails with AI...")
        personalized_emails = ai_service.batch_personalize(campaign, cleaned_emails)
        
        print(f"📝 Personalized {len(personalized_emails)} emails")
        
        # Step 4: Send emails
        print("📤 Sending emails via Gmail API...")
        send_results = send_bulk_emails(personalized_emails, delay=1.0)
        
        return {
            "success": True,
            "total": send_results["total"],
            "sent": send_results["sent"],
            "failed": send_results["failed"],
            "failures": send_results["failures"],
            "cleaned_emails": cleaned_emails,
            "personalized_emails": personalized_emails[:5]  # Preview first 5
        }


campaign_service = CampaignService()