from backend.models.schemas import RiskRequest, RiskAnalysis

def analyze_risk(request: RiskRequest) -> RiskAnalysis:
    time_left = request.remaining_time_hours
    progress = request.progress
    score = request.readiness_score

    if time_left < 12 and not progress.deployment:
        return RiskAnalysis(risk_level="HIGH", reason="Critical blocker: Deployment missing with less than 12 hours remaining.")
    elif time_left < 6 and not progress.demo_video:
        return RiskAnalysis(risk_level="HIGH", reason="Submission blocker: Demo video missing with less than 6 hours remaining.")
    elif time_left < 24 and not progress.mvp:
        return RiskAnalysis(risk_level="HIGH", reason="Severe delay: MVP incomplete with less than 24 hours remaining.")
    elif time_left < 24 and not progress.readme:
        return RiskAnalysis(risk_level="MEDIUM", reason="Documentation missing: README should be drafted before the final rush.")
    elif score < 50 and time_left < 24:
        return RiskAnalysis(risk_level="MEDIUM", reason="Overall readiness is low for this stage of the hackathon.")
    else:
        return RiskAnalysis(risk_level="LOW", reason="On track: Progress aligns safely with remaining time.")


