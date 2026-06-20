import json
import os
import httpx
from fastapi import APIRouter, HTTPException
from typing import List
from backend.models.schemas import (
    Profile,
    Resource,
    ContextualResourceRequest,
    Progress,
    ReadinessScore,
    WorkshopRecommendation,
    RiskRequest,
    RiskAnalysis,
    ActionRequest,
    NextBestAction,
    SuccessFactors,
    StrategistRequest,
    StrategistResponse,
    TeamFormationResult,
    MentorRequest,
    MentorRequestResponse,
    DiscordPayload,
    VenueIntelligenceResponse,
    BlockerRequest,
    BlockerAnalysis,
    ChatRequest,
    ChatResponse
)
from backend.services import (
    readiness_service, 
    resource_service, 
    workshop_service, 
    risk_service, 
    action_service,
    coach_service,
    strategist_service,
    formation_service,
    mentor_service,
    venue_service,
    blocker_service,
    chat_service
)


router = APIRouter()

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
PROFILE_PATH = os.path.join(DATA_DIR, "profile.json")

@router.post("/profile", response_model=Profile)
def save_profile(profile: Profile):
    with open(PROFILE_PATH, "w") as f:
        json.dump(profile.model_dump(), f)
    return profile

@router.get("/profile", response_model=Profile)
def get_profile():
    if not os.path.exists(PROFILE_PATH):
        raise HTTPException(status_code=404, detail="Profile not found")
    with open(PROFILE_PATH, "r") as f:
        return Profile(**json.load(f))

@router.delete("/profile")
def delete_profile():
    if os.path.exists(PROFILE_PATH):
        os.remove(PROFILE_PATH)
    return {"message": "Profile deleted"}

@router.get("/resources/all", response_model=List[Resource])
def fetch_all_resources():
    return resource_service.get_all_resources()

@router.post("/readiness", response_model=ReadinessScore)
def calculate_readiness_score(progress: Progress):
    return readiness_service.calculate_readiness(progress)

@router.post("/recommend-workshops", response_model=WorkshopRecommendation)
def get_workshop_recommendations(profile: Profile):
    return workshop_service.recommend_workshops(profile)

@router.post("/risk", response_model=RiskAnalysis)
def analyze_risk_endpoint(request: RiskRequest):
    return risk_service.analyze_risk(request)

@router.post("/next-action", response_model=NextBestAction)
def next_action_endpoint(request: ActionRequest):
    return action_service.get_next_best_action(request)

@router.post("/contextual-resources", response_model=List[Resource])
def fetch_contextual_resources(request: ContextualResourceRequest):
    return resource_service.get_contextual_resources(request)

@router.post("/success-factors", response_model=SuccessFactors)
def generate_success_factors_endpoint(request: ActionRequest):
    return coach_service.generate_success_factors(request)

@router.post("/strategist", response_model=StrategistResponse)
def run_strategist_engine(request: StrategistRequest):
    return strategist_service.generate_strategist_insights(request)

@router.post("/team-match", response_model=TeamFormationResult)
def match_teams_endpoint(request: dict):
    # Expected dict: {"profile": ProfileDict, "readiness_score": int, "missing_skills": list[str]}
    profile = Profile(**request["profile"])
    readiness_score = request.get("readiness_score", 0)
    missing_skills = request.get("missing_skills", [])
    return formation_service.match_teams(profile, readiness_score, missing_skills)

@router.post("/draft-mentor-request", response_model=MentorRequestResponse)
def draft_mentor_request_endpoint(request: MentorRequest):
    return mentor_service.draft_mentor_message(request)

@router.post("/discord-alert")
def send_discord_alert(payload: DiscordPayload):
    try:
        color = 3066993  # Green
        if payload.risk_level.upper() == "HIGH":
            color = 15158332  # Red
        elif payload.risk_level.upper() == "MEDIUM":
            color = 15105570  # Orange
            
        discord_embed = {
            "title": "🧭 Builder Compass AI - Status Alert",
            "description": "Live update from your team's hackathon project.",
            "color": color,
            "fields": [
                {
                    "name": "📊 Submission Readiness",
                    "value": f"**{payload.readiness_score}%**",
                    "inline": True
                },
                {
                    "name": "🚨 Risk Assessment",
                    "value": f"**{payload.risk_level}**",
                    "inline": True
                },
                {
                    "name": "🎯 Next Best Action",
                    "value": f"**{payload.action_title}**\n*Why:* {payload.action_reason}",
                    "inline": False
                }
            ],
            "footer": {
                "text": "Sent via Builder Compass AI Copilot"
            }
        }
        
        response = httpx.post(payload.webhook_url, json={"embeds": [discord_embed]})
        if response.status_code >= 400:
            raise HTTPException(status_code=response.status_code, detail=f"Discord webhook returned error: {response.text}")
            
        return {"status": "success", "message": "Alert dispatched to Discord successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to dispatch Discord alert: {str(e)}")

@router.get("/venue-intelligence", response_model=VenueIntelligenceResponse)
def get_venue_intelligence_endpoint():
    return venue_service.get_venue_intelligence()

@router.post("/analyze-blocker", response_model=BlockerAnalysis)
def analyze_blocker_endpoint(request: BlockerRequest):
    return blocker_service.analyze_blocker(request)

@router.post("/chat", response_model=ChatResponse)
def chatbot_endpoint(request: ChatRequest):
    response_text = chat_service.query_chatbot(
        message=request.message,
        chat_history=request.chat_history,
        profile=request.profile,
        readiness_score=request.readiness_score,
        insights=request.insights
    )
    return ChatResponse(response=response_text)




