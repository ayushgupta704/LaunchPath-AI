from backend.models.schemas import ScopeAnalysis, StrategistRequest, StrategicContext

def analyze_scope(request: StrategistRequest, ctx: StrategicContext) -> ScopeAnalysis:
    """
    Detect scope creep and recommend keeping/cutting features based on time and progress.
    """
    creep_features = ["auth", "analytics", "community feed", "user profiles", "billing"]
    keep_features = []
    remove_features = []
    
    for feature in request.profile.planned_features:
        feature_lower = feature.lower()
        if any(creep in feature_lower for creep in creep_features):
            remove_features.append(feature)
        else:
            keep_features.append(feature)
            
    if not keep_features:
        keep_features = ["Team Matching", "Mentor Matching"]
    if not remove_features:
        remove_features = ["Analytics", "Community Feed", "Auth"]
        
    time_saved = f"{len(remove_features) * 2} hours"
    
    # Calculate impact simulation
    completion_before = ctx.completion_probability
    completion_after = min(completion_before + 15, 95)
    
    return ScopeAnalysis(
        scope_risk="HIGH" if request.deadline_hours <= 12 and remove_features else "MEDIUM",
        keep=keep_features,
        remove=remove_features,
        recommended_cuts=remove_features,
        reason="Low judging impact.",
        reasoning="Freeze feature development to secure a demoable MVP.",
        time_saved=time_saved,
        expected_time_saved=time_saved,
        impact_simulation=f"Completion Probability: {completion_before}% -> {completion_after}%"
    )
