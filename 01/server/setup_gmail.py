# setup_gmail_env.py - Run this to get refresh_token in .env
import os
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from dotenv import load_dotenv, set_key

load_dotenv()

SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify'
]

def setup_gmail():
    """Setup Gmail API and save refresh_token to .env"""
    
    # Check if credentials.json exists
    if not os.path.exists('credentials.json'):
        print("❌ credentials.json not found!")
        print("   Download it from Google Cloud Console")
        return False
    
    print("🔐 Starting Gmail OAuth flow...")
    
    # Run OAuth flow
    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
    creds = flow.run_local_server(port=8080, prompt='consent')
    
    # Save to token.json
    with open('token.json', 'w') as token:
        token.write(creds.to_json())
    print("✅ Saved to token.json")
    
    # Save to .env file
    env_file = '.env'
    
    # Update or add CLIENT_ID and CLIENT_SECRET
    set_key(env_file, 'CLIENT_ID', creds.client_id)
    set_key(env_file, 'CLIENT_SECRET', creds.client_secret)
    
    # Get project_id from credentials.json
    with open('credentials.json', 'r') as f:
        import json
        creds_json = json.load(f)
        project_id = creds_json.get('installed', {}).get('project_id', '')
        if project_id:
            set_key(env_file, 'PROJECT_ID', project_id)
    
    # Save refresh_token
    if creds.refresh_token:
        set_key(env_file, 'REFRESH_TOKEN', creds.refresh_token)
        print("✅ Refresh token saved to .env")
    
    print("\n🎉 Setup complete! Your .env file now contains:")
    print(f"   CLIENT_ID={creds.client_id[:20]}...")
    print(f"   CLIENT_SECRET={creds.client_secret[:10]}...")
    print(f"   REFRESH_TOKEN={creds.refresh_token[:20]}...")
    
    return True

if __name__ == '__main__':
    setup_gmail()