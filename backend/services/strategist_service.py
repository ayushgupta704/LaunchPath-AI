import os
from fastapi import HTTPException
from groq import Groq
from backend.models.schemas import (
    StrategistRequest, 
    StrategistResponse, 
    StrategicContext, 
    WhyTeamsFailAnalysis,
    IdeaIntelligence,
    BuilderStrategy,
    ScopeAnalysis,
    Probabilities,
    SkillGapAnalysis,
    MentorIntelligence,
    JudgeSimulation,
    NextBestAction
)
from dotenv import load_dotenv

load_dotenv()

def build_strategic_context(request: StrategistRequest) -> StrategicContext:
    """
    Computes a cohesive Strategic Context by linking deadline, progress, readiness, 
    skill gaps, and active blockers.
    """
    # 1. Detect missing skill gaps based on skills vs planned features & stack
    skills_lower = [s.lower() for s in request.profile.skills]
    stack_lower = [t.lower() for t in request.profile.tech_stack]
    
    skill_gaps = []
    
    # Check if frontend is missing
    has_frontend_skill = any(
        "front" in s or "react" in s or "ui" in s or "ux" in s or "vue" in s or 
        "next" in s or "web" in s or "css" in s or "html" in s or "js" in s 
        for s in skills_lower
    )
    has_frontend_stack = any(
        "react" in t or "next" in t or "vue" in t or "web" in t or "front" in t or 
        "ui" in t or "ux" in t or "css" in t or "html" in t or "js" in t or 
        "flutter" in t or "tailwind" in t or "svelte" in t 
        for t in stack_lower
    )
    
    if has_frontend_stack and not has_frontend_skill:
        skill_gaps.append("Frontend")
    elif "ai engineer" in skills_lower and not has_frontend_skill:
        # Implicitly detect Frontend gap for AI engineer with no frontend skill
        skill_gaps.append("Frontend")

    # Check if backend is missing
    has_backend_skill = any(
        "python" in s or "back" in s or "node" in s or "api" in s or "fastapi" in s or 
        "django" in s or "flask" in s or "sql" in s or "db" in s or "postgres" in s 
        for s in skills_lower
    )
    has_backend_stack = any(
        "fastapi" in t or "node" in t or "api" in t or "flask" in t or "django" in t or 
        "sql" in t or "db" in t or "postgres" in t or "backend" in t or "supabase" in t 
        for t in stack_lower
    )
    if has_backend_stack and not has_backend_skill:
        skill_gaps.append("Backend")

    # 2. Estimate Risk Level
    from backend.services.risk_service import analyze_risk
    from backend.models.schemas import RiskRequest
    risk_req = RiskRequest(
        remaining_time_hours=request.deadline_hours,
        progress=request.profile.progress,
        readiness_score=request.readiness_score
    )
    risk_res = analyze_risk(risk_req)
    risk_level = risk_res.risk_level
    
    # 3. Base probability calculations (Causal Propagation)
    completion = 100
    p = request.profile.progress
    if not p.idea: completion -= 10
    if not p.mvp: completion -= 30
    if not p.deployment: completion -= 25
    if not p.readme: completion -= 15
    if not p.demo_video: completion -= 20
    
    if request.active_blocker:
        if request.active_blocker_severity == "Critical":
            completion -= 25
            risk_level = "HIGH"
        elif request.active_blocker_severity == "High":
            completion -= 15
            risk_level = "HIGH"
        else:
            completion -= 10
            
    if skill_gaps:
        completion -= 15
        
    completion = max(10, min(95, completion))
    
    winning = 80
    if request.readiness_score < 50: winning -= 15
    if not p.mvp: winning -= 20
    if not p.deployment: winning -= 20
    if request.active_blocker:
        winning -= 15
    if skill_gaps:
        winning -= 10
        
    winning = max(5, min(90, winning))

    return StrategicContext(
        current_stage=request.profile.current_stage,
        readiness_score=request.readiness_score,
        winning_probability=winning,
        completion_probability=completion,
        risk_level=risk_level,
        skill_gaps=skill_gaps,
        active_blocker=request.active_blocker,
        active_blocker_error=request.active_blocker_error,
        active_blocker_category=request.active_blocker_category,
        active_blocker_severity=request.active_blocker_severity,
        hours_remaining=request.deadline_hours
    )

def apply_strategic_guardrails(response: StrategistResponse, request: StrategistRequest, ctx: StrategicContext) -> StrategistResponse:
    """
    Enforces deterministic strategic outcomes to satisfy product requirements and case scenarios.
    """
    # Force skill gap alignment
    if "Frontend" in ctx.skill_gaps:
        if "Frontend" not in response.skill_gap_analysis.missing_skills:
            response.skill_gap_analysis.missing_skills.append("Frontend")
        if "Frontend" not in response.team_formation_intel_missing_skills:
            response.team_formation_intel_missing_skills.append("Frontend")
        response.skill_gap_analysis.team_risk = "High"
        response.skill_gap_analysis.expected_impact = "Largest completion risk. Missing frontend skill limits visual presentation capability."

    # Force Blocker propagation (Case 1)
    if request.active_blocker:
        response.next_best_action.action = f"Fix Blocker: {request.active_blocker}"
        response.next_best_action.reason = f"Resolving '{request.active_blocker}' is the single highest-priority task to unblock demo and deployment."
        response.next_best_action.estimated_time = "30 min"
        response.next_best_action.impact = "Critical"
        response.next_best_action.if_skipped = "Submission readiness remains stalled and testing is blocked."
        
        response.builder_strategy.biggest_risk = f"Deployment Blocker: {request.active_blocker}"
        response.builder_strategy.biggest_opportunity = "Fix Deployment"
        response.builder_strategy.current_situation = "MVP Built, but Vercel deployment error blocks progress."
        response.builder_strategy.recommended_focus = ["Fix Blocker First", "Deploy Application", "Verify Logs"]
        response.builder_strategy.recommended_actions = ["Check build environment logs", "Deploy MVP to Vercel", "Verify local build commands"]
        
        # Enforce DevOps mentor
        response.mentor_intelligence.recommended_mentor_type = "DevOps"
        response.mentor_intelligence.why = f"An active deployment blocker is present: {request.active_blocker}"
        
        # Causal probability chain
        response.probabilities.winning_probability = min(response.probabilities.winning_probability, 60)
        if "Deployment Missing" not in response.probabilities.negative_factors:
            response.probabilities.negative_factors.append("Deployment Missing")
        response.probabilities.best_improvement = "Fix Deployment"
        response.probabilities.expected_new_score = f"{response.probabilities.winning_probability}% -> {response.probabilities.winning_probability + 16}%"
        response.builder_strategy.expected_outcome = f"Winning Probability +16% ({response.probabilities.winning_probability}% -> {response.probabilities.winning_probability + 16}%)"

    # Force scope reduction (Case 2)
    if request.deadline_hours <= 12:
        from backend.services.scope_intelligence_service import analyze_scope
        response.scope_analysis = analyze_scope(request, ctx)

    # Force dynamic alignment of strategy text fields with checklist checkboxes to prevent visual contradictions
    p = request.profile.progress
    if not request.active_blocker:
        if p.demo_video and p.readme and p.deployment and p.mvp:
            response.builder_strategy.current_situation = "All major deliverables are complete (MVP built, deployed, README written, video ready). Focus on final polishing and pitching."
            response.builder_strategy.biggest_risk = "Minor presentation polish delays."
            response.builder_strategy.biggest_opportunity = "Perfecting the demo pitch."
        elif p.mvp and p.readme and p.demo_video and not p.deployment:
            response.builder_strategy.current_situation = "MVP is complete and demo materials are ready, but app deployment is missing."
            response.builder_strategy.biggest_risk = "Deployment Missing: App is local only, preventing judge testing."
            response.builder_strategy.biggest_opportunity = "Deploy MVP to cloud hosting."
            response.next_best_action.action = "Deploy MVP"
            response.next_best_action.reason = "Deployment is the final missing deliverable needed to make the project testable for judges."
            response.next_best_action.estimated_time = "30 min"
            response.next_best_action.impact = "High"
        elif p.mvp and not p.deployment:
            response.builder_strategy.current_situation = "MVP is complete and functional, but app deployment is missing."
            response.builder_strategy.biggest_risk = "Deployment is missing, preventing online testing."
            response.builder_strategy.biggest_opportunity = "Deploy the application to cloud hosting."
            response.next_best_action.action = "Deploy MVP"
            response.next_best_action.reason = "Having a deployable URL is essential for the final demo submission."
            response.next_best_action.estimated_time = "30 min"
            response.next_best_action.impact = "High"
        elif not p.mvp:
            response.builder_strategy.current_situation = "Project is in the planning or early MVP development phase."
            response.builder_strategy.biggest_risk = "MVP Incomplete: Core features are not yet built or defined."
            response.builder_strategy.biggest_opportunity = "Define and build the minimum viable product (MVP)."
            response.next_best_action.action = "Build MVP"
            response.next_best_action.reason = "A functional MVP is the core foundation of a successful hackathon project."
            response.next_best_action.estimated_time = "4 hours"
            response.next_best_action.impact = "High"

    from backend.services.failure_analysis_service import analyze_failure_modes
    response.why_teams_fail = analyze_failure_modes(request, ctx)
    return response

def generate_fallback_response(request: StrategistRequest, ctx: StrategicContext) -> StrategistResponse:
    """
    Generates a structured StrategistResponse locally when external Groq API is rate-limited.
    """
    idea = IdeaIntelligence(
        project_type=request.profile.project_category,
        complexity="Medium (Fallback Engine)",
        biggest_failure_risk="Execution delay due to lack of time.",
        strongest_advantage="Clear problem scope.",
        most_valuable_feature="Core engine recommendation loop.",
        least_valuable_feature="User authentication flow."
    )
    
    b_strat = BuilderStrategy(
        build=request.profile.planned_features[:2] if request.profile.planned_features else ["Core Engine"],
        remove=request.profile.planned_features[2:] if len(request.profile.planned_features) > 2 else ["Unnecessary features"],
        reason="Focusing strictly on core demo features due to hackathon time limitations.",
        current_situation="Project in build phase.",
        biggest_opportunity="Finalize and deploy MVP.",
        biggest_risk="Feature creep.",
        recommended_focus=["Build core MVP", "App deployment"],
        recommended_actions=["Freeze non-essential features", "Run local builds"],
        expected_outcome="Probabilities set based on local rules."
    )
    
    from backend.services.scope_intelligence_service import analyze_scope
    scope = analyze_scope(request, ctx)
    
    prob = Probabilities(
        completion_probability=ctx.completion_probability,
        winning_probability=ctx.winning_probability,
        reason="Strategic metrics pre-calculated using the local context parser.",
        weakness="General project saturation.",
        completion_if_scope_reduced=ctx.completion_probability + 15,
        winning_if_scope_reduced=ctx.winning_probability + 10,
        positive_factors=["Core project milestones checked"],
        negative_factors=["Missing deployment" if not request.profile.progress.deployment else "Missing video"],
        most_influential_factor="Deployment status",
        best_improvement="Deploy MVP",
        expected_new_score="Odds increase upon deployment."
    )
    
    sg = SkillGapAnalysis(
        current_strengths=request.profile.skills,
        missing_skills=ctx.skill_gaps if ctx.skill_gaps else ["None identified"],
        team_risk="Medium",
        expected_impact="Skill gap slows down UI/presentation implementation."
    )
    
    mentor = MentorIntelligence(
        recommended_mentor_type="DevOps" if not request.profile.progress.deployment else "General Mentor",
        why="Deployment remains the biggest risk.",
        expertise=["Docker", "Vercel", "Railway"] if not request.profile.progress.deployment else ["Backend", "Frontend"]
    )
    
    judge = JudgeSimulation(
        problem_relevance="7/10",
        innovation="7/10",
        execution_feasibility="8/10",
        ai_usage="7/10",
        likely_concern="Focus on visual presentation and deployable URL.",
        recommendation="Prioritize shipping a functional build over slides.",
        top_strength="Practical utility.",
        top_weakness="UX and design polish."
    )
    
    nba = NextBestAction(
        action="Deploy MVP" if request.profile.progress.mvp and not request.profile.progress.deployment else "Build MVP" if not request.profile.progress.mvp else "Draft Presentation",
        reason="Unblocks final testing and demonstration.",
        impact="High",
        estimated_time="30 min",
        if_skipped="Readiness remains below completion levels.",
        if_completed_readiness="Checklist score increases.",
        if_completed_risk="Project risk decreases.",
        if_completed_score_increase="+20%"
    )
    
    from backend.services.failure_analysis_service import analyze_failure_modes
    res = StrategistResponse(
        idea_intelligence=idea,
        builder_strategy=b_strat,
        scope_analysis=scope,
        probabilities=prob,
        skill_gap_analysis=sg,
        team_formation_intel_missing_skills=ctx.skill_gaps,
        mentor_intelligence=mentor,
        judge_simulation=judge,
        next_best_action=nba,
        why_teams_fail=analyze_failure_modes(request, ctx)
    )
    
    return apply_strategic_guardrails(res, request, ctx)

def generate_strategist_insights(request: StrategistRequest) -> StrategistResponse:
    # 1. Build Strategic Context (always computed locally)
    ctx = build_strategic_context(request)
    request.strategic_context = ctx

    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
             # Gracefully degrade to fallback if API key is missing
             print("DEBUG [Strategist Service Warning]: GROQ_API_KEY missing. Falling back to local context engine.")
             return generate_fallback_response(request, ctx)
             
        client = Groq(api_key=api_key)
        
        # Build strategic blocker context
        blocker_context = "None active"
        if request.active_blocker:
            blocker_context = f"""
            - Blocker: "{request.active_blocker}"
            - Category: {request.active_blocker_category if request.active_blocker_category else 'N/A'}
            - Severity: {request.active_blocker_severity if request.active_blocker_severity else 'N/A'}
            - Logs/Errors: "{request.active_blocker_error if request.active_blocker_error else 'No logs provided'}"
            """
            
        prompt = f"""
        Act as the ultimate AI Hackathon Strategist, Product Architect, and Judge. Your goal is to maximize the builder's chance of shipping and winning.
        Analyze their project comprehensively and return a SINGLE JSON response matching the StrategistResponse schema.
        
        USER PROFILE:
        - Name: {request.profile.name}
        - Skills: {', '.join(request.profile.skills)}
        - Team Size: {request.profile.team_size}
        
        PROJECT DETAILS:
        - Category: {request.profile.project_category}
        - Description: {request.profile.project_description}
        - Planned Features: {', '.join(request.profile.planned_features)}
        - Tech Stack: {', '.join(request.profile.tech_stack)}
        - Current Stage: {request.profile.current_stage}
        
        CURRENT STATUS & PRE-CALCULATED STRATEGIC CONTEXT:
        - Deadline Hours Remaining: {request.deadline_hours}
        - Readiness Score: {request.readiness_score}%
        - Progress Milestones: {request.profile.progress.model_dump_json()}
        - Active Blocker: {blocker_context}
        - Computed Strategic Context:
          - Baseline Completion Probability: {ctx.completion_probability}%
          - Baseline Winning Probability: {ctx.winning_probability}%
          - Baseline Risk Level: {ctx.risk_level}
          - Identified Skill Gaps: {', '.join(ctx.skill_gaps) if ctx.skill_gaps else 'None'}
        
        CRITICAL RULES FOR STRATEGIC CAUSALITY:
        
        [CASE 1: ACTIVE BLOCKER INSTRUCTIONS]
        - If an active blocker exists (e.g. Vercel deployment error, docker crashes):
          1. "builder_strategy": Set the "biggest_risk" to the blocker, the "biggest_opportunity" to resolving it, and recommended actions to fix it first.
          2. "next_best_action": The "action" MUST be to resolve that active blocker.
          3. "mentor_intelligence": Recommend a DevOps or relevant technical mentor (e.g., Jane Doe/John Smith).
          4. "probabilities": Deduct winning/completion probability to reflect active blocker blockages.
          5. Set the "expected_outcome" of fixing it, showing how resolving the blocker increases probabilities.
          
        [CASE 2: EXTREME TIME DEADLINE SCOPE PRUNING]
        - If the deadline is short (e.g., < 12 hours remaining) and progress is incomplete:
          1. "scope_analysis": Identify feature creep. Recommend keeping core features (e.g., Team/Mentor matching, core demo items) and REMOVING non-essential features (e.g., user profiles, auth, community feeds, analytical dashboards).
          2. Rationale: Explain that low-impact/high-effort items must be frozen to secure a demoable MVP.
          3. Calculate "time_saved" realistically.
          
        [CASE 3: SKILL GAP & PLACEMENT MATCHING]
        - Analyze user skills vs stack:
          1. If the builder has "AI/Backend" skills but no "Frontend/UI" skills:
             - "skill_gap_analysis": Set "missing_skills" to include "Frontend/UI".
             - "team_formation_intel_missing_skills": Include "Frontend" so placement logic matches them with a Frontend developer.
             - Ensure "team_risk" reflects the development slowdown due to UI gaps.
             
        INSTRUCTIONS FOR JSON OUTPUT FIELDS:
        1. "idea_intelligence": Analyze complexity, value, advantage, and biggest failure risk.
        
        2. "builder_strategy": Upgrade with detailed context:
           - "build" / "remove": Explicit lists of features to focus on vs. remove.
           - "reason": Summary justification of the focus.
           - "current_situation": Strategic assessment of their current progress relative to the deadline.
           - "biggest_opportunity": The single most leverageable action they can take.
           - "biggest_risk": The most dangerous threat to their submission (e.g. Scope creep, deployment delay).
           - "recommended_focus": List of 3 areas they must direct energy towards.
           - "recommended_actions": 3 specific immediate steps.
           - "expected_outcome": Outcome prediction, e.g. "Winning Probability: 55% -> 72% once MVP is deployed."
           
        3. "next_best_action": The single most critical task they should work on right now. Include estimates for completion impact.
        
        4. "scope_analysis": Cut feature creep:
           - "scope_risk": "HIGH", "MEDIUM", or "LOW".
           - "recommended_cuts": Features to remove.
           - "reason" / "expected_time_saved": Justification and saved time.
           - "keep": List of features they MUST keep to maintain a functional core.
           - "remove": List of features they MUST cut.
           - "reasoning": Rationale for these cuts.
           - "time_saved": e.g., "8 hours".
           - "impact_simulation": Expected changes in probabilities, e.g. "Completion Probability: 52% -> 81%".
           
        5. "probabilities": Enhanced explainable winning/completion odds:
           - Estimate "completion_probability" and "winning_probability" (0-100%).
           - Provide "reason" and "weakness".
           - Provide "completion_if_scope_reduced" and "winning_if_scope_reduced".
           - "positive_factors": List of 2-3 factors boosting their chance.
           - "negative_factors": List of 2-3 factors dragging down their chance (e.g. active blocker, deployment missing).
           - "most_influential_factor": The element with the highest impact.
           - "best_improvement": The single action that yields the largest percentage gains.
           - "expected_new_score": Projected score jump, e.g. "62% -> 78%".
           
        6. "why_teams_fail": Detailed risk assessment:
           - "top_failure_risks": List of top 3 failure modes (e.g., Scope creep, deployment blocker, poor presentation prep).
           - "probability_of_failure": Likelihood of failing to ship/present successfully (0-100%).
           - "reasoning": Concrete reasoning based on stage, skills, and blockers.
           - "recovery_plan": List of 3 step-by-step actions to recover.
           
        7. "skill_gap_analysis": Tech stack gaps vs. profile skills.
        8. "team_formation_intel_missing_skills": Top 2 missing skills (simple list).
        9. "mentor_intelligence": DevOps, AI, Frontend, or general mentor recommendations based on current blockers and stack.
        10. "judge_simulation": Scores and likely concerns.
        
        Return ONLY valid JSON matching exactly this schema:
        {StrategistResponse.model_json_schema()}
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are an expert Hackathon AI Strategist. You output only structured JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        res_obj = StrategistResponse.model_validate_json(response.choices[0].message.content)
        
        # Apply deterministic guardrails to make scenarios extremely reliable
        final_res = apply_strategic_guardrails(res_obj, request, ctx)
        return final_res
        
    except Exception as e:
        # Graceful degradation fallback on rate limits or service timeouts
        print(f"DEBUG [Strategist Service Warning]: Groq call failed ({str(e)}). Falling back to local rules-based engine.")
        return generate_fallback_response(request, ctx)
