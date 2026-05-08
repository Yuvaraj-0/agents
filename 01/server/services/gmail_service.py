"""Gmail API Service for sending and reading emails - Using .env"""

import os
import base64
from email.message import EmailMessage
from datetime import datetime
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import List, Dict
import time
import json

load_dotenv()

class GmailService:
    """Gmail API service using credentials from .env"""
    
    def __init__(self):
        self.service = None
        self.creds = None
        self.token_file = 'token.json'
        self._authenticate()
    
    def _get_credentials_from_env(self):
        """Create credentials object from .env variables"""
        try:
            # Check if we have token.json first (preferred)
            if os.path.exists(self.token_file):
                print("📂 Loading existing token.json...")
                creds = Credentials.from_authorized_user_file(
                    self.token_file,
                    self._get_scopes()
                )
                if creds and creds.valid:
                    return creds
                elif creds and creds.expired and creds.refresh_token:
                    print("🔄 Token expired, refreshing...")
                    creds.refresh(Request())
                    self._save_token(creds)
                    return creds
            
            # If no token.json, create from .env (but need refresh token)
            client_id = os.getenv("CLIENT_ID")
            client_secret = os.getenv("CLIENT_SECRET")
            refresh_token = os.getenv("REFRESH_TOKEN")
            
            if client_id and client_secret and refresh_token:
                print("📂 Creating credentials from .env...")
                creds = Credentials(
                    token=None,
                    refresh_token=refresh_token,
                    client_id=client_id,
                    client_secret=client_secret,
                    token_uri="https://oauth2.googleapis.com/token"
                )
                
                # Refresh to get valid token
                if creds.expired:
                    creds.refresh(Request())
                    self._save_token(creds)
                
                return creds
            
            print("⚠️ No valid credentials found. Run setup_gmail.py first!")
            return None
            
        except Exception as e:
            print(f"❌ Error loading credentials: {e}")
            return None
    
    def _get_scopes(self):
        """Return required OAuth scopes"""
        return [
            'https://www.googleapis.com/auth/gmail.send',
            'https://www.googleapis.com/auth/gmail.readonly',
            'https://www.googleapis.com/auth/gmail.modify'
        ]
    
    def _save_token(self, creds):
        """Save credentials to token.json"""
        if creds:
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
            print(f"💾 Token saved to {self.token_file}")
    
    def _authenticate(self):
        """Authenticate and build service"""
        try:
            self.creds = self._get_credentials_from_env()
            
            if not self.creds or not self.creds.valid:
                print("❌ Authentication failed!")
                print("   Please run: python setup_gmail.py")
                return False
            
            self.service = build('gmail', 'v1', credentials=self.creds)
            print("✅ Gmail API service ready")
            
            # Test the connection
            profile = self.service.users().getProfile(userId="me").execute()
            print(f"   Authenticated as: {profile.get('emailAddress')}")
            
            return True
            
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            return False
    
    def send_email(self, to_email: str, subject: str, body: str) -> Dict:
        """Send a single email"""
        try:
            if not self.service:
                if not self._authenticate():
                    return {"success": False, "error": "Not authenticated"}
            
            message = EmailMessage()
            message.set_content(body)
            message["To"] = to_email
            message["From"] = "me"
            message["Subject"] = subject
            
            encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            result = self.service.users().messages().send(
                userId="me",
                body={"raw": encoded_message}
            ).execute()
            
            print(f"✅ Email sent to {to_email}")
            return {"success": True, "message_id": result["id"]}
        
        except HttpError as error:
            error_msg = f"HTTP Error: {error.status_code}"
            print(f"❌ {error_msg}")
            
            # If unauthorized, try to re-authenticate
            if error.status_code == 401:
                print("🔄 Re-authenticating...")
                self._authenticate()
                return self.send_email(to_email, subject, body)
            
            return {"success": False, "error": error_msg}
        
        except Exception as error:
            print(f"❌ Error: {str(error)}")
            return {"success": False, "error": str(error)}
    
    def send_bulk_emails(self, emails: List[Dict], delay: float = 1.0) -> Dict:
        """Send multiple emails"""
        results = {
            "total": len(emails),
            "sent": 0,
            "failed": 0,
            "failures": []
        }
        
        print(f"\n📧 Sending {len(emails)} emails...")
        print("="*50)
        
        for i, email_data in enumerate(emails):
            result = self.send_email(
                email_data['recipient'],
                email_data['personalized_subject'],
                email_data['personalized_body']
            )
            
            if result["success"]:
                results["sent"] += 1
                print(f"✅ [{i+1}/{len(emails)}] Sent to {email_data['recipient']}")
            else:
                results["failed"] += 1
                results["failures"].append({
                    "email": email_data['recipient'],
                    "error": result.get("error")
                })
                print(f"❌ [{i+1}/{len(emails)}] Failed: {email_data['recipient']}")
            
            if i < len(emails) - 1:
                time.sleep(delay)
        
        print(f"\n📊 Results: {results['sent']} sent, {results['failed']} failed")
        return results
    
    def read_recent_emails(self, max_results: int = 10) -> Dict:
        """Read recent emails"""
        try:
            if not self.service:
                if not self._authenticate():
                    return {"success": False, "error": "Not authenticated"}
            
            results = self.service.users().messages().list(
                userId="me",
                maxResults=max_results
            ).execute()
            
            messages = results.get("messages", [])
            emails = []
            
            for msg in messages:
                msg_data = self.service.users().messages().get(
                    userId="me",
                    id=msg["id"]
                ).execute()
                
                subject = "No Subject"
                if "payload" in msg_data and "headers" in msg_data["payload"]:
                    for header in msg_data["payload"]["headers"]:
                        if header["name"] == "Subject":
                            subject = header["value"]
                            break
                
                emails.append({
                    "id": msg["id"],
                    "subject": subject,
                    "snippet": msg_data.get("snippet", "")
                })
            
            return {"success": True, "emails": emails, "total": len(emails)}
        
        except Exception as e:
            return {"success": False, "error": str(e)}


# Create singleton instance
gmail_service = GmailService()

# Backward compatibility functions
def send_single_email(to_email: str, subject: str, body: str) -> Dict:
    return gmail_service.send_email(to_email, subject, body)

def send_bulk_emails(emails: List[Dict], delay: float = 1.0) -> Dict:
    return gmail_service.send_bulk_emails(emails, delay)

def read_recent_emails(max_results: int = 10) -> Dict:
    return gmail_service.read_recent_emails(max_results)