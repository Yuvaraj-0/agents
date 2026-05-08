
"""AI Service using LangChain and Gemma 3 via Ollama - Batch Processing"""

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import List, Dict
import os
import json
import re
import time
from dotenv import load_dotenv

load_dotenv()


def _is_valid_email(email: str) -> bool:
    """Basic email validation using regex"""
    if not email or not isinstance(email, str):
        return False
    email = email.strip()
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


class AIService:
    def __init__(self, batch_size: int = 3, batch_delay: float = 5.0):
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model_name = os.getenv("GEMMA_MODEL", "gemma3:4b")
        self.batch_size = batch_size
        self.batch_delay = batch_delay
        self.ai_available = False
        
        try:
            self.llm = ChatOllama(
                model=self.model_name,
                base_url=self.base_url,
                temperature=0.7,
                top_p=0.9,
                num_ctx=8192,
            )
            self.ai_available = True
            print(f"✅ AI Service initialized: {self.model_name}")
        except Exception as e:
            print(f"⚠️ AI Service unavailable ({e}). Using basic validation fallback.")
            self.llm = None
    
    def _basic_clean(self, scraped_emails: List[Dict]) -> List[Dict]:
        """
        Fallback cleaning using basic regex validation.
        Used when AI is unavailable or AI cleaning fails.
        """
        results = []
        for item in scraped_emails:
            email = str(item.get('email', '')).strip().lower()
            
            if not _is_valid_email(email):
                print(f"   ⚠️ Skipped invalid email: '{email}'")
                continue
            
            # Extract shop name from domain if not provided
            shop_name = item.get('shop_name', '')
            if not shop_name:
                domain = email.split('@')[1] if '@' in email else ''
                shop_name = domain.split('.')[0].title() if domain else 'Unknown'
            
            results.append({
                'email': email,
                'shop_name': shop_name,
                'confidence': 0.8,
                'source': item.get('source', 'unknown')
            })
            print(f"   ✅ Valid: {email} ({shop_name})")
        
        return results
    
    def clean_scraped_data(self, scraped_emails: List[Dict]) -> List[Dict]:
        """Clean scraped emails - uses AI with basic validation fallback"""
        if not scraped_emails:
            print("⚠️ No emails to clean")
            return []
        
        # Pre-filter: remove entries with empty or clearly invalid emails
        filtered = []
        for item in scraped_emails:
            email = str(item.get('email', '')).strip()
            if email and '@' in email:
                filtered.append(item)
            else:
                print(f"   🗑️ Pre-filtered invalid entry: {item}")
        
        if not filtered:
            print("⚠️ All emails were invalid after pre-filtering")
            return []
        
        print(f"\n🧹 Cleaning {len(filtered)} items...")
        
        # If AI is not available, use basic validation
        if not self.ai_available or not self.llm:
            print("📋 Using basic email validation (AI unavailable)")
            results = self._basic_clean(filtered)
            print(f"✅ Cleaning complete: {len(results)} valid emails")
            return results
        
        # Try AI cleaning, fall back to basic if it fails
        try:
            ai_results = self._ai_clean(filtered)
            if ai_results:
                print(f"✅ AI Cleaning complete: {len(ai_results)} valid emails")
                return ai_results
            else:
                print("⚠️ AI returned 0 results, falling back to basic validation")
                results = self._basic_clean(filtered)
                print(f"✅ Fallback cleaning complete: {len(results)} valid emails")
                return results
        except Exception as e:
            print(f"❌ AI cleaning failed ({e}), using basic validation")
            results = self._basic_clean(filtered)
            print(f"✅ Fallback cleaning complete: {len(results)} valid emails")
            return results
    
    def _ai_clean(self, scraped_emails: List[Dict]) -> List[Dict]:
        """Clean scraped emails using AI in batches"""
        all_results = []
        total = len(scraped_emails)
        num_batches = (total + self.batch_size - 1) // self.batch_size
        
        print(f"   Processing {total} items in {num_batches} batches (AI)...")
        
        for batch_num in range(num_batches):
            start = batch_num * self.batch_size
            end = min(start + self.batch_size, total)
            batch = scraped_emails[start:end]
            
            print(f"📦 Batch {batch_num + 1}: Processing items {start + 1}-{end}")
            
            # Build a clear text prompt WITHOUT JSON in the instruction
            items_text = ""
            for i, item in enumerate(batch):
                items_text += f"Item {i+1}: Email: {item.get('email', 'unknown')}, Shop: {item.get('shop_name', 'unknown')}, Source: {item.get('source', 'unknown')}\n"
            
            # Create prompt - NO curly braces in the system message
            prompt_text = f"""You are a data cleaning AI. Process these {len(batch)} items.

For each item, determine if the email is valid and extract the shop name.

Output your response as a JSON array with exactly {len(batch)} objects.
Each object must have these fields: email, shop_name, confidence

Example format for 2 items:
[
  {{"email": "valid@example.com", "shop_name": "Example Shop", "confidence": 0.95}},
  {{"email": "invalid", "shop_name": "Unknown", "confidence": 0.0}}
]

Now process these items:
{items_text}

Output only the JSON array, nothing else."""
            
            try:
                # Invoke the LLM directly without using ChatPromptTemplate complex features
                response = self.llm.invoke(prompt_text)
                response_text = response.content
                print(f"   Response received: {response_text[:150]}...")
                
                # Extract JSON array
                json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
                if json_match:
                    cleaned_items = json.loads(json_match.group())
                    for i, cleaned in enumerate(cleaned_items):
                        if cleaned.get('confidence', 0) > 0.5 and '@' in cleaned.get('email', ''):
                            all_results.append({
                                'email': cleaned.get('email'),
                                'shop_name': cleaned.get('shop_name', batch[i].get('shop_name', 'Unknown')),
                                'confidence': cleaned.get('confidence', 0.5),
                                'source': batch[i].get('source', 'unknown')
                            })
                            print(f"   ✅ Cleaned: {cleaned.get('email')}")
                        else:
                            print(f"   ⚠️ Invalid/low confidence for item {i+1}")
                else:
                    print(f"   ❌ Could not extract JSON from response")
                    
            except Exception as e:
                print(f"   ❌ Batch error: {e}")
            
            if batch_num < num_batches - 1:
                print(f"   ⏳ Waiting {self.batch_delay}s before next batch...")
                time.sleep(self.batch_delay)
        
        return all_results
    
    def batch_personalize(self, campaign: Dict, recipients: List[Dict]) -> List[Dict]:
        """Personalize emails - uses AI when available, simple template replacement as fallback"""
        if not recipients:
            return []
        
        # If AI is not available, use simple template replacement
        if not self.ai_available or not self.llm:
            print("📋 Using basic personalization (AI unavailable)")
            return self._basic_personalize(campaign, recipients)
        
        try:
            ai_results = self._ai_personalize(campaign, recipients)
            if ai_results:
                return ai_results
            else:
                print("⚠️ AI personalization returned 0, using basic fallback")
                return self._basic_personalize(campaign, recipients)
        except Exception as e:
            print(f"❌ AI personalization failed ({e}), using basic fallback")
            return self._basic_personalize(campaign, recipients)
    
    def _basic_personalize(self, campaign: Dict, recipients: List[Dict]) -> List[Dict]:
        """Simple template-based personalization fallback"""
        results = []
        for rec in recipients:
            shop_name = rec.get('shop_name', 'Valued Customer')
            subject = campaign['subject'].replace('{shop_name}', shop_name)
            body = campaign['body'].replace('{shop_name}', shop_name)
            
            results.append({
                'recipient': rec['email'],
                'shop_name': shop_name,
                'personalized_subject': subject,
                'personalized_body': body
            })
            print(f"   ✅ Personalized: {shop_name} ({rec['email']})")
        
        print(f"✅ Basic personalization complete: {len(results)} emails")
        return results
    
    def _ai_personalize(self, campaign: Dict, recipients: List[Dict]) -> List[Dict]:
        """Personalize emails in batches using AI"""
        all_results = []
        total = len(recipients)
        num_batches = (total + self.batch_size - 1) // self.batch_size
        
        print(f"\n✍️ Personalizing {total} emails in {num_batches} batches...")
        
        for batch_num in range(num_batches):
            start = batch_num * self.batch_size
            end = min(start + self.batch_size, total)
            batch = recipients[start:end]
            
            print(f"📦 Batch {batch_num + 1}: Personalizing items {start + 1}-{end}")
            
            # Build items text
            items_text = ""
            for i, rec in enumerate(batch):
                items_text += f"""
Item {i+1}:
- Shop Name: {rec['shop_name']}
- Email: {rec['email']}
- Original Subject: {campaign['subject']}
- Original Body: {campaign['body']}
---"""
            
            prompt_text = f"""You are an email personalization expert. Personalize these {len(batch)} emails.

For each item, insert the shop name naturally into the subject and body.
Replace any {{shop_name}} placeholder with the actual shop name.

Output your response as a JSON array with exactly {len(batch)} objects.
Each object must have: personalized_subject, personalized_body

Example for 1 item:
[
  {{"personalized_subject": "Special Offer for Best Buy", "personalized_body": "Dear Best Buy team, we have a special offer for you."}}
]

Now process these items:
{items_text}

Output only the JSON array, nothing else."""
            
            try:
                response = self.llm.invoke(prompt_text)
                response_text = response.content
                print(f"   Response received: {response_text[:150]}...")
                
                json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
                if json_match:
                    personalized = json.loads(json_match.group())
                    for i, p in enumerate(personalized):
                        all_results.append({
                            'recipient': batch[i]['email'],
                            'shop_name': batch[i]['shop_name'],
                            'personalized_subject': p.get('personalized_subject', campaign['subject']),
                            'personalized_body': p.get('personalized_body', campaign['body'])
                        })
                        print(f"   ✅ Personalized: {batch[i]['shop_name']}")
                else:
                    print(f"   ❌ Could not extract JSON from response")
                    
            except Exception as e:
                print(f"   ❌ Batch error: {e}")
            
            if batch_num < num_batches - 1:
                print(f"   ⏳ Waiting {self.batch_delay}s before next batch...")
                time.sleep(self.batch_delay)
        
        print(f"✅ Personalization complete: {len(all_results)} emails")
        return all_results

    def classify_category(self, text: str) -> str:
        """Classify business category from text"""
        if not self.llm:
            return "general"
        response = self.llm.invoke(f"Classify this business into one category (electronics, clothing, grocery, restaurant, furniture, beauty, automotive, pharmacy): {text}. Reply with just the category word.")
        return response.content.strip().lower()


ai_service = AIService()
