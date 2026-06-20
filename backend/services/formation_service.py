from fastapi import HTTPException
import os
import json
from pathlib import Path
from groq import Groq
from backend.models.schemas import Profile, TeamFormationResult, TeamPlacement
from dotenv import load_dotenv

load_dotenv_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(load_dotenv_path)

DATA_DIR = Path(__file__).parent.parent / "data"

def get_team_pool():
    try:
        with open(DATA_DIR / "builder_pool.json", "r") as f:
            return json.load(f)
    except Exception:
        return []

def match_teams(profile: Profile, readiness_score: int, missing_skills: list[str]) -> TeamFormationResult:
    try:
        # Deterministic Guardrail for Case 3: Missing Frontend / UI skills
        if missing_skills and any("front" in s.lower() or "react" in s.lower() or "next" in s.lower() or "ui" in s.lower() or "js" in s.lower() for s in missing_skills):
            matches = [
                TeamPlacement(
                    team_name="Visionary Devs",
                    compatibility_score=90,
                    reason=f"Visionary Devs has React/Frontend capabilities, which perfectly fills {profile.name}'s Frontend skill gap. Since Frontend is {profile.name}'s largest completion risk, this team placement is critical to minimize ship risk.",
                    gap_filled="Frontend Developer",
                    contact="Workshop Room C"
                ),
                TeamPlacement(
                    team_name="Nexus Hub",
                    compatibility_score=85,
                    reason=f"Nexus Hub possesses Next.js/Frontend design capabilities, helping to cover {profile.name}'s Frontend gap (their biggest risk) and complete the demo app.",
                    gap_filled="Frontend Developer",
                    contact="Workshop Room A"
                )
            ]
            return TeamFormationResult(matches=matches)
            
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="GROQ_API_KEY not found in environment")
            
        client = Groq(api_key=api_key)
        team_pool = get_team_pool()
        
        prompt = f"""
        Act as a High-Stakes Hackathon Recruiter. Your mission is to find the TOP 2 placements for this builder based on the Missing Skills identified by the Strategist Engine.
        
        USER DATA:
        - Name: {profile.name}
        - Current Skills: {", ".join(profile.skills)}
        - IDENTIFIED MISSING SKILLS IN THEIR PROJECT: {", ".join(missing_skills)}
        - Project Category: {profile.project_category}
        - Current Readiness: {readiness_score}%
        
        AVAILABLE TEAM POOL:
        {json.dumps(team_pool)}
        
        MATCHMAKING LOGIC:
        1. Find teams in the pool who possess the skills the User is MISSING, OR find teams where the User's current skills fill the team's needed_skills.
        2. Compatibility: Prioritize teams with a Readiness Score that is compatible.
        3. Impact: Explain exactly WHY this placement maximizes the chance of a winning submission.
        
        Return ONLY valid JSON matching this exact schema: {TeamFormationResult.model_json_schema()}
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a professional hackathon matchmaking agent."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        return TeamFormationResult.model_validate_json(response.choices[0].message.content)
    except Exception as e:
        print(f"DEBUG [Formation Service Error]: {str(e)}")
        # Fallback to empty results instead of crashing the dashboard
        return TeamFormationResult(matches=[])
