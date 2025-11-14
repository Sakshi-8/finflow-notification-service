from fastapi import FastAPI, HTTPException, Depends, Header, Query
from datetime import datetime, timedelta
from typing import Optional, List
from pydantic import BaseModel
import uvicorn
import os
from dotenv import load_dotenv
import httpx
import pandas as pd

load_dotenv()

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:8001")
WALLET_SERVICE_URL = os.getenv("WALLET_SERVICE_URL", "http://localhost:8002")
PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://localhost:8003")
KYC_SERVICE_URL = os.getenv("KYC_SERVICE_URL", "http://localhost:8005")

app = FastAPI(title="Notification Service", version="1.0.0")

class ReportRequest(BaseModel):
    report_type: str
    start_date: datetime
    end_date: datetime
    filters: Optional[dict] = None

class ReportResponse(BaseModel):
    report_id: str
    report_type: str
    generated_at: datetime
    data: dict

async def verify_user_token(authorization: str = Header(...)):
    """INDIRECT DEPENDENCY on Auth Service (Module A)"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{AUTH_SERVICE_URL}/api/auth/verify-token",
                headers={"Authorization": authorization}
            )
            if response.status_code == 200:
                return response.json()
            raise HTTPException(status_code=401, detail="Invalid token")
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Auth service unavailable")

@app.get("/")
async def root():
    return {
        "service": "Notification Service (Module D)",
        "version": "1.0.0",
        "dependencies": ["Auth Service (A)", "Payment Service (C)"],
        "features": ["Email notifications", "SMS alerts", "In-app notifications"]
    }

@app.post("/api/notifications/send")
async def send_notification(
    user_id: int,
    message: str,
    notification_type: str = "email",
    user_data: dict = Depends(verify_user_token)
):
    """
    Send notification to user
    DEPENDENCY: Gets user contact info from Auth Service
    """
    return {
        "status": "sent",
        "user_id": user_id,
        "notification_type": notification_type,
        "timestamp": datetime.utcnow()
    }

@app.get("/api/notifications/history")
async def get_notification_history(
    user_id: Optional[int] = None,
    limit: int = 50,
    user_data: dict = Depends(verify_user_token)
):
    """
    Get notification history for user
    CASCADED from: Payment Service events
    """
    return {
        "user_id": user_id or user_data['user_id'],
        "notifications": [],
        "total": 0
    }

@app.post("/api/notifications/preferences")
async def update_notification_preferences(
    user_id: int,
    preferences: dict,
    user_data: dict = Depends(verify_user_token)
):
    """Update user notification preferences"""
    return {
        "status": "updated",
        "user_id": user_id,
        "preferences": preferences
    }

@app.get("/health")
async def health_check():
    """Health check with dependency status"""
    auth_healthy = False
    payment_healthy = False
    
    try:
        async with httpx.AsyncClient() as client:
            auth_response = await client.get(f"{AUTH_SERVICE_URL}/health", timeout=2.0)
            auth_healthy = auth_response.status_code == 200
            
            payment_response = await client.get(f"{PAYMENT_SERVICE_URL}/health", timeout=2.0)
            payment_healthy = payment_response.status_code == 200
    except:
        pass
    
    all_healthy = auth_healthy and payment_healthy
    
    return {
        "status": "healthy" if all_healthy else "degraded",
        "service": "notification-service",
        "module": "D",
        "dependencies": {
            "auth-service": "healthy" if auth_healthy else "unhealthy",
            "payment-service": "healthy" if payment_healthy else "unhealthy"
        },
        "cascade_info": {
            "direct_dependencies": ["Auth (A)", "Payment (C)"],
            "event_consumers": ["user.created", "user.kyc_updated", "payment.completed"],
            "impact_note": "Sends notifications based on events from upstream services"
        },
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("SERVICE_PORT", 8004)))
