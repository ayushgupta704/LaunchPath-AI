import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.models.schemas import Profile, Progress, StrategistRequest

client = TestClient(app)

def test_case_1_blocker_propagation():
    """
    Case 1: Blocker Propagation
    Input:
      Current Stage: MVP Built
      Blocker: Vercel Deployment Error
    Expected:
      Builder Strategy: Focus/action on Deploy First / Fix Deployment
      Next Best Action: Fix Vercel/Deployment Blocker
      Risk Level in Risk / Strategist: High / High Risk
      Mentor: DevOps / DevOps Engineer
      Winning Probability: Reduced / Dropped (compared to no blocker)
    """
    profile = Profile(
        name="Alice Case1",
        skills=["Python", "FastAPI", "React"],
        experience_level="Advanced",
        goal="Win Hackathon",
        project_category="Agentic AI",
        current_stage="MVP",
        progress=Progress(idea=True, mvp=True, deployment=False, readme=False, demo_video=False),
        project_description="A cool AI coding assistant application.",
        planned_features=["Core Engine", "Vercel Deployment"],
        tech_stack=["React", "FastAPI", "Groq"]
    )

    request_payload = {
        "profile": profile.model_dump(),
        "deadline_hours": 12,
        "readiness_score": 40,
        "active_blocker": "Vercel Deployment Error",
        "active_blocker_error": "Build failed: Command 'npm run build' not found",
        "active_blocker_category": "Deployment",
        "active_blocker_severity": "Critical"
    }

    response = client.post("/strategist", json=request_payload)
    assert response.status_code == 200
    data = response.json()

    # Assertions for Case 1
    # 1. Builder Strategy says deploy/fix deployment
    biggest_risk = data["builder_strategy"]["biggest_risk"]
    biggest_opportunity = data["builder_strategy"]["biggest_opportunity"]
    assert "deploy" in biggest_risk.lower() or "vercel" in biggest_risk.lower() or "blocker" in biggest_risk.lower()
    assert "deploy" in biggest_opportunity.lower() or "blocker" in biggest_opportunity.lower() or "fix" in biggest_opportunity.lower()

    # 2. Next Best Action is fixing deployment
    nba = data["next_best_action"]["action"]
    assert "deploy" in nba.lower() or "blocker" in nba.lower() or "fix" in nba.lower() or "vercel" in nba.lower()

    # 3. Mentor recommends DevOps
    mentor_type = data["mentor_intelligence"]["recommended_mentor_type"]
    assert "devops" in mentor_type.lower() or "infrastructure" in mentor_type.lower()

    # 4. Winning probability is reduced (e.g. less than 75% or negative factor lists deployment missing)
    negatives = data["probabilities"]["negative_factors"]
    assert any("deploy" in n.lower() or "blocker" in n.lower() or "error" in n.lower() or "missing" in n.lower() for n in negatives)


def test_case_2_scope_reduction():
    """
    Case 2: Extreme Time Deadline Scope Pruning
    Input:
      Features: Team Matching, Mentor Matching, Analytics, Community Feed, Auth
      Time Remaining: 6 Hours
    Expected:
      Scope Reduction recommendations:
        KEEP: Team Matching, Mentor Matching
        REMOVE: Analytics, Community Feed, Auth
      Reason: Low judging impact / High complexity for short time
    """
    profile = Profile(
        name="Bob Case2",
        skills=["Python", "React"],
        experience_level="Intermediate",
        goal="Complete project",
        project_category="Hackathon Utility",
        current_stage="MVP",
        progress=Progress(idea=True, mvp=False, deployment=False, readme=False, demo_video=False),
        project_description="A dashboard helper with Team Matching, Mentor Matching, Analytics, Community Feed, and Auth.",
        planned_features=["Team Matching", "Mentor Matching", "Analytics", "Community Feed", "Auth"],
        tech_stack=["React", "FastAPI"]
    )

    request_payload = {
        "profile": profile.model_dump(),
        "deadline_hours": 6,
        "readiness_score": 20,
        "active_blocker": "",
        "active_blocker_error": "",
        "active_blocker_category": "",
        "active_blocker_severity": ""
    }

    response = client.post("/strategist", json=request_payload)
    assert response.status_code == 200
    data = response.json()

    # Assertions for Case 2
    scope = data["scope_analysis"]
    keep = [k.lower() for k in scope.get("keep", [])]
    remove = [r.lower() for r in scope.get("remove", scope.get("recommended_cuts", []))]
    
    # Verify that Team Matching and Mentor Matching are kept or not removed
    assert any("team" in k or "mentor" in k for k in keep)
    
    # Verify that Analytics, Community Feed, Auth are removed
    assert any("auth" in r or "login" in r or "account" in r for r in remove)
    assert any("analytics" in r or "dashboard" in r or "chart" in r for r in remove)
    assert any("feed" in r or "community" in r or "social" in r for r in remove)


def test_case_3_skill_gap():
    """
    Case 3: Skill Gap & Team Match
    Input:
      AI Engineer, No Frontend Skill
    Expected:
      Skill Gap: Frontend
      Team Match: Frontend Developer
      Why: Largest completion risk / Biggest Risk
    """
    profile = Profile(
        name="Charlie Case3",
        skills=["Python", "FastAPI", "AI/ML", "Backend", "AI Engineer"],
        experience_level="Advanced",
        goal="Win Hackathon",
        project_category="Generative AI Tool",
        current_stage="Idea",
        progress=Progress(idea=True, mvp=False, deployment=False, readme=False, demo_video=False),
        project_description="An AI project requiring a beautiful frontend UI, backend APIs, and vector search.",
        planned_features=["AI Engine", "Frontend UI", "API Server"],
        tech_stack=["Python", "FastAPI", "React", "Tailwind"]
    )

    # 1. Check missing skills detected by Strategist
    request_payload = {
        "profile": profile.model_dump(),
        "deadline_hours": 36,
        "readiness_score": 10,
        "active_blocker": "",
        "active_blocker_error": "",
        "active_blocker_category": "",
        "active_blocker_severity": ""
    }

    response_strat = client.post("/strategist", json=request_payload)
    assert response_strat.status_code == 200
    strat_data = response_strat.json()

    # Assertions for Strategist Skill Gap
    missing_skills = strat_data["skill_gap_analysis"]["missing_skills"]
    assert any("frontend" in s.lower() or "ui" in s.lower() or "react" in s.lower() or "js" in s.lower() or "web" in s.lower() for s in missing_skills)

    # 2. Check Team Match Endpoint
    team_req = {
        "profile": profile.model_dump(),
        "readiness_score": 10,
        "missing_skills": missing_skills
    }
    response_team = client.post("/team-match", json=team_req)
    assert response_team.status_code == 200
    team_data = response_team.json()

    # Assertions for Team Match (should match teams needing Python/AI or providing Frontend)
    assert len(team_data["matches"]) > 0
    # The reasons should highlight completion risks/Frontend gaps
    first_match = team_data["matches"][0]
    assert "frontend" in first_match["reason"].lower() or "ui" in first_match["reason"].lower() or "react" in first_match["reason"].lower() or "developer" in first_match["reason"].lower() or "design" in first_match["reason"].lower()
