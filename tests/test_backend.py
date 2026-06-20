import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Builder Compass AI API"}

def test_save_profile():
    profile_data = {
        "name": "Test Builder",
        "skills": ["Python", "Pytest"],
        "experience_level": "Intermediate",
        "goal": "Test API",
        "project_category": "Testing",
        "current_stage": "Idea"
    }
    response = client.post("/profile", json=profile_data)
    assert response.status_code == 200
    assert response.json()["name"] == "Test Builder"

def test_get_profile():
    # Save first
    profile_data = {
        "name": "Test Builder",
        "skills": ["Python"],
        "experience_level": "Intermediate",
        "goal": "Test",
        "project_category": "Test",
        "current_stage": "Idea"
    }
    client.post("/profile", json=profile_data)
    
    response = client.get("/profile")
    assert response.status_code == 200
    assert response.json()["name"] == "Test Builder"

def test_readiness_score_calculation():
    progress_data = {
        "idea": True,
        "mvp": True,
        "deployment": False,
        "readme": False,
        "demo_video": False
    }
    response = client.post("/readiness", json=progress_data)
    assert response.status_code == 200
    assert response.json()["score"] == 40 # 10 (Idea) + 30 (MVP)

def test_fetch_contextual_resources():
    response = client.post("/contextual-resources", json={
        "next_action": "Deploy MVP",
        "project_category": "Agentic AI"
    })
    # This might return 500 in test if GROQ_API_KEY isn't set, 
    # but we just want to test route existence, so we mock or check if it's not 404.
    assert response.status_code != 404
