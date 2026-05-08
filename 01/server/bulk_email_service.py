
import pandas as pd
import io
import time
from gmail_service import send_gmail

def read_emails_from_excel(file_content: bytes) -> list:
    """Extract email addresses from Excel file"""
    try:
        df = pd.read_excel(io.BytesIO(file_content))
        
        # Try to find email column
        email_column = None
        for col in df.columns:
            if 'email' in col.lower():
                email_column = col
                break
        
        if not email_column:
            email_column = df.columns[0]
        
        emails = df[email_column].dropna().tolist()
        emails = [str(e).strip().lower() for e in emails if '@' in str(e)]
        
        return emails
    except Exception as e:
        raise Exception(f"Error reading Excel: {str(e)}")

def read_emails_from_csv(file_content: bytes) -> list:
    """Extract email addresses from CSV file"""
    try:
        df = pd.read_csv(io.BytesIO(file_content))
        
        email_column = None
        for col in df.columns:
            if 'email' in col.lower():
                email_column = col
                break
        
        if not email_column:
            email_column = df.columns[0]
        
        emails = df[email_column].dropna().tolist()
        emails = [str(e).strip().lower() for e in emails if '@' in str(e)]
        
        return emails
    except Exception as e:
        raise Exception(f"Error reading CSV: {str(e)}")

def send_bulk_emails(emails: list, subject: str, body: str, delay: float = 1.0):
    """Send same email to multiple recipients"""
    results = {
        "total": len(emails),
        "sent": 0,
        "failed": 0,
        "failures": []
    }
    
    for i, email in enumerate(emails):
        try:
            result = send_gmail(email, subject, body)
            
            if result["success"]:
                results["sent"] += 1
                print(f"✅ [{i+1}/{len(emails)}] Sent to {email}")
            else:
                results["failed"] += 1
                results["failures"].append({"email": email, "error": result["error"]})
                print(f"❌ [{i+1}/{len(emails)}] Failed: {email} - {result['error']}")
        
        except Exception as e:
            results["failed"] += 1
            results["failures"].append({"email": email, "error": str(e)})
            print(f"❌ [{i+1}/{len(emails)}] Error: {email} - {str(e)}")
        
        time.sleep(delay)
    
    return results
