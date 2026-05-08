"""FastAPI Backend for AI-Powered Email Campaigns"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
from dotenv import load_dotenv
import os

load_dotenv()

# Import services
from services.gmail_service import read_recent_emails, send_single_email
from services.ai_service import ai_service
from services.campaign_service import campaign_service
from datetime import datetime

# Create FastAPI app
app = FastAPI(
    title="AI Email Campaign API",
    description="AI-powered email automation with LangChain + Gemma 3",
    version="1.0.0"
)

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============ Models ============

class CampaignRequest(BaseModel):
    subject: str
    body: str
    category: str


class CampaignResponse(BaseModel):
    success: bool
    total: int
    sent: int
    failed: int
    failures: Optional[List[Dict]] = None
    error: Optional[str] = None


class EmailRequest(BaseModel):
    to: str
    subject: str
    body: str


class EmailResponse(BaseModel):
    success: bool
    message_id: Optional[str] = None
    error: Optional[str] = None


class CleanRequest(BaseModel):
    emails: List[Dict]


class PersonalizeRequest(BaseModel):
    campaign: Dict
    recipients: List[Dict]


# ============ Health Check ============

@app.get("/")
def root():
    return {
        "message": "AI Email Campaign API is running!",
        "status": "healthy",
        "ai_model": os.getenv("GEMMA_MODEL", "gemma3:4b"),
        "langchain": "integrated"
    }


@app.get("/api/ai/health")
async def ai_health():
    """Check AI service status"""
    try:
        test_response = ai_service.classify_category("test electronics store")
        return {
            "success": True,
            "status": "available",
            "model": ai_service.model_name
        }
    except Exception as e:
        return {
            "success": False,
            "status": "unavailable",
            "error": str(e)
        }


# ============ Email Endpoints ============

@app.post("/api/send-email", response_model=EmailResponse)
async def send_email(request: EmailRequest):
    """Send a single email"""
    result = send_single_email(request.to, request.subject, request.body)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return result 


@app.get("/api/read-emails")
async def read_emails(max_results: int = 10):
    """Read recent emails"""
    result = read_recent_emails(max_results)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return result


@app.get("/api/account-info")
async def account_info():
    """Get Gmail account information"""
    try:
        from services.gmail_service import get_gmail_service
        service = get_gmail_service()
        profile = service.users().getProfile(userId="me").execute()
        return {
            "success": True,
            "email": profile.get("emailAddress"),
            "messages_total": profile.get("messagesTotal"),
            "threads_total": profile.get("threadsTotal")
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============ Campaign Endpoints ============

@app.post("/api/campaign/scrape")
async def scrape_emails(request: Dict):
    """Step 1: Scrape emails based on category"""
    category = request.get("category")
    if not category:
        raise HTTPException(status_code=400, detail="Category is required")
    
    # Log the request
    print(f"\n{'='*60}")
    print(f"📋 SCRAPING REQUEST RECEIVED")
    print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Category: {category}")
    print(f"{'='*60}")
    
    from services.scraper_service import scraper_service
    results = await scraper_service.scrape_category(category)
    
    # Log the scraped results
    print(f"\n📧 SCRAPED DATA RESULTS:")
    print(f"   Total items found: {len(results)}")
    print(f"   {'-'*40}")
    
    for idx, item in enumerate(results, 1):
        print(f"   [{idx}] Shop: {item.get('shop_name', 'Unknown')}")
        print(f"       Email: {item.get('email', 'No email')}")
        print(f"       Source: {item.get('source', 'unknown')}")
        print(f"       {'-'*40}")
    
    print(f"\n✅ Returning {len(results)} items to frontend")
    print(f"{'='*60}\n")
    
    return {
        "success": True,
        "emails": results,
        "total": len(results)
    }


@app.post("/api/campaign/clean")
async def clean_emails(request: CleanRequest):
    """Step 2: Clean scraped emails using AI"""
    try:
        # Log incoming data for debugging
        print(f"\n{'='*60}")
        print(f"🧹 CLEAN REQUEST RECEIVED")
        print(f"   Total items: {len(request.emails)}")
        for idx, item in enumerate(request.emails[:5], 1):
            print(f"   [{idx}] email='{item.get('email', 'MISSING')}', shop='{item.get('shop_name', 'MISSING')}'")
        if len(request.emails) > 5:
            print(f"   ... and {len(request.emails) - 5} more")
        print(f"{'='*60}")
        
        cleaned = ai_service.clean_scraped_data(request.emails)
        
        print(f"✅ Returning {len(cleaned)} cleaned emails to frontend")
        
        return {
            "success": True,
            "cleaned_emails": cleaned,
            "total": len(cleaned)
        }
    except Exception as e:
        print(f"❌ Clean endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/campaign/personalize")
async def personalize_emails(request: PersonalizeRequest):
    """Step 3: Personalize emails using AI"""
    try:
        personalized = ai_service.batch_personalize(
            request.campaign,
            request.recipients
        )
        return {
            "success": True,
            "personalized": personalized,
            "total": len(personalized)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/campaign/send")
async def send_campaign_emails(request: Dict):
    """Step 4: Send personalized emails"""
    try:
        from services.gmail_service import send_bulk_emails
        results = send_bulk_emails(request.get("personalized_emails", []))
        return {"success": True, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/campaign/run", response_model=CampaignResponse)
async def run_full_campaign(request: CampaignRequest):
    """
    Run complete campaign: Scrape → Clean → Personalize → Send
    """
    try:
        result = await campaign_service.run_campaign(request.dict())
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error"))
        
        return CampaignResponse(
            success=True,
            total=result["total"],
            sent=result["sent"],
            failed=result["failed"],
            failures=result.get("failures")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ AI Chat Endpoint ============

class ChatRequest(BaseModel):
    message: str
    system_prompt: Optional[str] = None


@app.post("/api/ai/chat")
async def ai_chat(request: ChatRequest):
    """Simple chat with Gemma 3"""
    try:
        response = ai_service.llm.invoke(request.message)
        return {"success": True, "response": response.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ Run Server ============
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)