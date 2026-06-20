import pytest
from unittest.mock import MagicMock, patch
from backend.models.schemas import Profile, Progress, RiskRequest, ActionRequest
from backend.services import workshop_service, risk_service, action_service

@patch('backend.services.workshop_service.Groq')
def test_recommend_workshops_mock(mock_groq_client):
    # Setup mock response
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"must_attend": [], "recommended": [], "skip": []}'
    mock_groq_client.return_value.chat.completions.create.return_value = mock_response
    
    profile = Profile(
        name="Test", 
        skills=["Python"], 
        experience_level="Beginner", 
        goal="Test", 
        project_category="Test", 
        current_stage="Idea"
    )
    
    result = workshop_service.recommend_workshops(profile)
    assert hasattr(result, 'must_attend')
    mock_groq_client.return_value.chat.completions.create.assert_called_once()

def test_analyze_risk_deterministic():
    # Test high risk due to missing deployment near deadline
    request = RiskRequest(
        remaining_time_hours=10,
        progress=Progress(mvp=True, deployment=False),
        readiness_score=70
    )
    result = risk_service.analyze_risk(request)
    assert result.risk_level == "HIGH"

    # Test low risk
    request_safe = RiskRequest(
        remaining_time_hours=30,
        progress=Progress(idea=True, mvp=True, deployment=True, readme=True, demo_video=True),
        readiness_score=100
    )
    result_safe = risk_service.analyze_risk(request_safe)
    assert result_safe.risk_level == "LOW"

@patch('backend.services.action_service.Groq')
def test_get_next_action_mock(mock_groq_client):
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"action": "Test Action", "reason": "Test Reason", "impact": "High", "estimated_time": "30 min", "if_skipped": "Risk increases", "if_completed_readiness": "55% -> 75%", "if_completed_risk": "Medium -> Low", "if_completed_score_increase": "+20%"}'
    mock_groq_client.return_value.chat.completions.create.return_value = mock_response
    
    profile = Profile(
        name="Test", 
        skills=["Python"], 
        experience_level="Beginner", 
        goal="Test", 
        project_category="Test", 
        current_stage="Idea"
    )
    request = ActionRequest(
        profile=profile,
        progress=Progress(),
        deadline_hours=10
    )
    
    result = action_service.get_next_best_action(request)
    assert result.action == "Test Action"


