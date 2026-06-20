from backend.models.schemas import WhyTeamsFailAnalysis, StrategistRequest, StrategicContext

def analyze_failure_modes(request: StrategistRequest, ctx: StrategicContext) -> WhyTeamsFailAnalysis:
    """
    Predict likely failure modes based on stage, skills, blockers, and time remaining.
    """
    risks = []
    recovery = []
    
    if request.active_blocker:
        risks.append(f"Active Blocker: {request.active_blocker}")
        recovery.append(f"Resolve blocker: {request.active_blocker}")
        
    if "Frontend" in ctx.skill_gaps:
        risks.append("Missing Frontend Skills")
        recovery.append("Match with React/Next.js developer in team matchmaking")
        
    if not request.profile.progress.deployment:
        risks.append("Deployment Not Completed")
        recovery.append("Deploy to Vercel/Railway/Render")
        
    if request.deadline_hours <= 12 and not request.profile.progress.mvp:
        risks.append("Scope Creep (Incomplete MVP)")
        recovery.append("Cut auth/analytics and focus on core demo features")
        
    if not risks:
        risks = ["Presentation Polish", "QA Testing"]
        recovery = ["Practice demo pitch", "Verify submission links"]
        
    probability_of_failure = max(5, min(95, 100 - ctx.completion_probability))
    
    return WhyTeamsFailAnalysis(
        top_failure_risks=risks[:3],
        probability_of_failure=probability_of_failure,
        reasoning=f"Identified {len(risks)} high risk factors dragging down completion odds.",
        recovery_plan=recovery[:3]
    )
