from pydantic import BaseModel, Field
from typing import List, Optional

class Progress(BaseModel):
    idea: bool = Field(default=False)
    mvp: bool = Field(default=False)
    deployment: bool = Field(default=False)
    readme: bool = Field(default=False)
    demo_video: bool = Field(default=False)

class Profile(BaseModel):
    name: str = Field(..., json_schema_extra={"example": "Alice Builder"})
    skills: List[str] = Field(..., json_schema_extra={"example": ["Python", "AI/ML"]})
    experience_level: str = Field(..., json_schema_extra={"example": "Intermediate"})
    goal: str = Field(..., json_schema_extra={"example": "Win Hackathon"})
    project_category: str = Field(..., json_schema_extra={"example": "Agentic AI"})
    current_stage: str = Field(..., json_schema_extra={"example": "Idea"})
    progress: Progress = Field(default_factory=Progress)
    project_description: str = Field(default="", json_schema_extra={"example": "An autonomous AI coding assistant."})
    planned_features: List[str] = Field(default_factory=list, json_schema_extra={"example": ["Auth", "Dashboard", "AI Engine", "Payments"]})
    tech_stack: List[str] = Field(default_factory=list, json_schema_extra={"example": ["React", "FastAPI", "PostgreSQL", "Groq"]})
    team_size: int = Field(default=1, json_schema_extra={"example": 2})

class Workshop(BaseModel):
    id: str = Field(..., json_schema_extra={"example": "w1"})
    title: str = Field(..., json_schema_extra={"example": "Agentic Architecture with Google Cloud"})
    topics: List[str] = Field(..., json_schema_extra={"example": ["Agents", "GCP", "Architecture"]})
    difficulty: str = Field(..., json_schema_extra={"example": "Intermediate"})
    type: str = Field(..., json_schema_extra={"example": "Technical"})
    expected_benefit: str = Field(default="", json_schema_extra={"example": "Improves agent design for your current project."})
    expected_impact: str = Field(default="", json_schema_extra={"example": "High"})
    day: Optional[str] = Field(default="", json_schema_extra={"example": "Day 2 - Integrate"})
    venue: Optional[str] = Field(default="", json_schema_extra={"example": "Main Stage A"})


class WorkshopRecommendation(BaseModel):
    must_attend: List[Workshop]
    recommended: List[Workshop]
    skip: List[Workshop]

class Resource(BaseModel):
    category: str = Field(..., json_schema_extra={"example": "Hosting"})
    name: str = Field(..., json_schema_extra={"example": "Railway"})
    url: str = Field(..., json_schema_extra={"example": "https://railway.app"})
    description: str = Field(..., json_schema_extra={"example": "Deploy your apps instantly."})
    why_recommended: List[str] = Field(default_factory=list, json_schema_extra={"example": ["Free tier", "Python support", "Fast setup"]})

class ContextualResourceRequest(BaseModel):
    next_action: str = Field(..., json_schema_extra={"example": "Deploy MVP"})
    project_category: str = Field(..., json_schema_extra={"example": "Agentic AI"})

class TaskEstimate(BaseModel):
    task: str = Field(..., json_schema_extra={"example": "Deployment"})
    time: str = Field(..., json_schema_extra={"example": "2 hrs"})

class TeamPlacement(BaseModel):
    team_name: str = Field(..., json_schema_extra={"example": "Team Alpha"})
    compatibility_score: int = Field(..., json_schema_extra={"example": 95})
    reason: str = Field(..., json_schema_extra={"example": "They need your Python skills to complete their agent."})
    gap_filled: str = Field(..., json_schema_extra={"example": "Python Expert"})
    contact: str = Field(..., json_schema_extra={"example": "Lounge B, Table 4"})

class TeamFormationResult(BaseModel):
    matches: List[TeamPlacement]

class SuccessFactors(BaseModel):
    biggest_blocker: str = Field(..., json_schema_extra={"example": "Lack of deployment prevents testing."})
    coach_advice: str = Field(..., json_schema_extra={"example": "Focus immediately on getting a basic version live, even if it's just a landing page."})
    largest_gap: str = Field(..., json_schema_extra={"example": "Deployment"})
    why_it_matters: List[str] = Field(default_factory=list, json_schema_extra={"example": ["Demo recording blocked", "User testing blocked"]})
    expected_impact: str = Field(..., json_schema_extra={"example": "High"})
    timeline_prediction: List[TaskEstimate] = Field(default_factory=list)

class ScoreBreakdown(BaseModel):
    item: str = Field(..., json_schema_extra={"example": "Idea Complete"})
    points: int = Field(..., json_schema_extra={"example": 10})

class ReadinessScore(BaseModel):
    score: int = Field(..., json_schema_extra={"example": 85})
    missing_items: List[str] = Field(..., json_schema_extra={"example": ["Deployment", "Video"]})
    recommendations: List[str] = Field(..., json_schema_extra={"example": ["Deploy MVP as soon as possible."]})
    breakdown: List[ScoreBreakdown] = Field(default_factory=list)

class RiskAnalysis(BaseModel):
    risk_level: str = Field(..., json_schema_extra={"example": "HIGH RISK"})
    reason: str = Field(..., json_schema_extra={"example": "Deployment is missing with only 12 hours left."})

class NextBestAction(BaseModel):
    action: str = Field(..., json_schema_extra={"example": "Deploy MVP"})
    reason: str = Field(..., json_schema_extra={"example": "Deployment blocks testing, demo and submission."})
    impact: str = Field(..., json_schema_extra={"example": "High"})
    estimated_time: str = Field(..., json_schema_extra={"example": "30 min"})
    if_skipped: str = Field(..., json_schema_extra={"example": "Readiness remains below 70% and testing is blocked."})
    if_completed_readiness: str = Field(..., json_schema_extra={"example": "55% -> 75%"})
    if_completed_risk: str = Field(..., json_schema_extra={"example": "Medium -> Low"})
    if_completed_score_increase: str = Field(..., json_schema_extra={"example": "+20%"})

class RiskRequest(BaseModel):
    remaining_time_hours: int = Field(..., json_schema_extra={"example": 12})
    progress: Progress
    readiness_score: int = Field(..., json_schema_extra={"example": 50})

class ActionRequest(BaseModel):
    profile: Profile
    progress: Progress
    deadline_hours: int = Field(..., json_schema_extra={"example": 12})

class IdeaIntelligence(BaseModel):
    project_type: str = Field(..., json_schema_extra={"example": "Agentic AI SaaS"})
    complexity: str = Field(..., json_schema_extra={"example": "8/10"})
    biggest_failure_risk: str = Field(..., json_schema_extra={"example": "Feature Creep"})
    strongest_advantage: str = Field(..., json_schema_extra={"example": "AI Decision Engine"})
    most_valuable_feature: str = Field(..., json_schema_extra={"example": "Core Recommendation Loop"})
    least_valuable_feature: str = Field(..., json_schema_extra={"example": "User Profiles"})

class BuilderStrategy(BaseModel):
    build: List[str] = Field(..., json_schema_extra={"example": ["Core Engine", "Simple UI"]})
    remove: List[str] = Field(..., json_schema_extra={"example": ["Authentication", "Community Feed"]})
    reason: str = Field(..., json_schema_extra={"example": "Auth adds no judging value. Focus on the demoable AI."})
    # Strategic upgrades
    current_situation: Optional[str] = Field(default="", json_schema_extra={"example": "MVP completed, deployment missing."})
    biggest_opportunity: Optional[str] = Field(default="", json_schema_extra={"example": "Deploying the application."})
    biggest_risk: Optional[str] = Field(default="", json_schema_extra={"example": "Adding new features instead of polishing."})
    recommended_focus: Optional[List[str]] = Field(default_factory=list, json_schema_extra={"example": ["Deploy MVP", "Record Demo", "Improve README"]})
    recommended_actions: Optional[List[str]] = Field(default_factory=list, json_schema_extra={"example": ["Freeze new development", "Run local builds", "Draft submission docs"]})
    expected_outcome: Optional[str] = Field(default="", json_schema_extra={"example": "Winning Probability: 58% -> 76%"})

class ScopeAnalysis(BaseModel):
    scope_risk: str = Field(..., json_schema_extra={"example": "HIGH"})
    recommended_cuts: List[str] = Field(..., json_schema_extra={"example": ["Analytics", "Auth"]})
    reason: str = Field(..., json_schema_extra={"example": "High effort, low impact for a 5-day hackathon."})
    expected_time_saved: str = Field(..., json_schema_extra={"example": "6 hours"})
    # Strategic upgrades
    keep: Optional[List[str]] = Field(default_factory=list, json_schema_extra={"example": ["Submission Readiness", "Team Formation"]})
    remove: Optional[List[str]] = Field(default_factory=list, json_schema_extra={"example": ["Analytics Dashboard", "Authentication", "Community Feed"]})
    reasoning: Optional[str] = Field(default="", json_schema_extra={"example": "High implementation effort, low judging impact."})
    time_saved: Optional[str] = Field(default="", json_schema_extra={"example": "8 hours"})
    impact_simulation: Optional[str] = Field(default="", json_schema_extra={"example": "Completion Probability: 52% -> 81% | Winning Probability: 47% -> 69%"})

class Probabilities(BaseModel):
    completion_probability: int = Field(..., json_schema_extra={"example": 42})
    winning_probability: int = Field(..., json_schema_extra={"example": 68})
    reason: str = Field(..., json_schema_extra={"example": "Strong AI Usage but missing deployment."})
    weakness: str = Field(..., json_schema_extra={"example": "Crowded Category"})
    completion_if_scope_reduced: int = Field(..., json_schema_extra={"example": 83})
    winning_if_scope_reduced: int = Field(..., json_schema_extra={"example": 82})
    # Explainable winning probability upgrades
    positive_factors: Optional[List[str]] = Field(default_factory=list, json_schema_extra={"example": ["Working MVP", "Strong AI Integration"]})
    negative_factors: Optional[List[str]] = Field(default_factory=list, json_schema_extra={"example": ["Deployment Missing", "Demo Video Missing"]})
    most_influential_factor: Optional[str] = Field(default="", json_schema_extra={"example": "Deployment status"})
    best_improvement: Optional[str] = Field(default="", json_schema_extra={"example": "Deploy MVP"})
    expected_new_score: Optional[str] = Field(default="", json_schema_extra={"example": "62% -> 78%"})

class WhyTeamsFailAnalysis(BaseModel):
    top_failure_risks: List[str] = Field(default_factory=list, json_schema_extra={"example": ["Scope Creep", "Deployment Incomplete"]})
    probability_of_failure: int = Field(default=0, json_schema_extra={"example": 42})
    reasoning: str = Field(default="", json_schema_extra={"example": "Large unfinished scope and unresolved deployment risk."})
    recovery_plan: List[str] = Field(default_factory=list, json_schema_extra={"example": ["Freeze feature development", "Deploy MVP", "Record demo"]})

class StrategicContext(BaseModel):
    current_stage: str = Field(..., json_schema_extra={"example": "Idea"})
    readiness_score: int = Field(..., json_schema_extra={"example": 50})
    winning_probability: int = Field(..., json_schema_extra={"example": 60})
    completion_probability: int = Field(..., json_schema_extra={"example": 70})
    risk_level: str = Field(..., json_schema_extra={"example": "Medium"})
    skill_gaps: List[str] = Field(default_factory=list)
    active_blocker: Optional[str] = Field(default="")
    active_blocker_error: Optional[str] = Field(default="")
    active_blocker_category: Optional[str] = Field(default="")
    active_blocker_severity: Optional[str] = Field(default="")
    hours_remaining: int = Field(..., json_schema_extra={"example": 24})

class SkillGapAnalysis(BaseModel):
    current_strengths: List[str] = Field(..., json_schema_extra={"example": ["AI", "Backend"]})
    missing_skills: List[str] = Field(..., json_schema_extra={"example": ["Frontend", "UI/UX"]})
    team_risk: str = Field(..., json_schema_extra={"example": "Medium"})
    expected_impact: str = Field(..., json_schema_extra={"example": "Development speed reduced for UI tasks."})

class MentorIntelligence(BaseModel):
    recommended_mentor_type: str = Field(..., json_schema_extra={"example": "DevOps Engineer"})
    why: str = Field(..., json_schema_extra={"example": "Deployment is currently the largest project blocker."})
    expertise: List[str] = Field(..., json_schema_extra={"example": ["Docker", "Vercel"]})

class JudgeSimulation(BaseModel):
    problem_relevance: str = Field(..., json_schema_extra={"example": "8/10"})
    innovation: str = Field(..., json_schema_extra={"example": "7/10"})
    execution_feasibility: str = Field(..., json_schema_extra={"example": "9/10"})
    ai_usage: str = Field(..., json_schema_extra={"example": "8/10"})
    likely_concern: str = Field(..., json_schema_extra={"example": "The project might feel like just another dashboard."})
    recommendation: str = Field(..., json_schema_extra={"example": "Emphasize execution intelligence."})
    top_strength: str = Field(..., json_schema_extra={"example": "Clear target audience."})
    top_weakness: str = Field(..., json_schema_extra={"example": "Lack of visual polish."})

class StrategistResponse(BaseModel):
    idea_intelligence: IdeaIntelligence
    builder_strategy: BuilderStrategy
    scope_analysis: ScopeAnalysis
    probabilities: Probabilities
    skill_gap_analysis: SkillGapAnalysis
    team_formation_intel_missing_skills: List[str] = Field(default_factory=list, description="Passed internally to trigger the formation logic")
    mentor_intelligence: MentorIntelligence
    judge_simulation: JudgeSimulation
    next_best_action: NextBestAction
    why_teams_fail: Optional[WhyTeamsFailAnalysis] = None

class StrategistRequest(BaseModel):
    profile: Profile
    deadline_hours: int
    readiness_score: int
    active_blocker: Optional[str] = Field(default="")
    active_blocker_error: Optional[str] = Field(default="")
    active_blocker_category: Optional[str] = Field(default="")
    active_blocker_severity: Optional[str] = Field(default="")
    strategic_context: Optional[StrategicContext] = None

class MentorRequest(BaseModel):
    profile: Profile
    mentor_name: str
    mentor_expertise: List[str]
    blocker_description: str

class MentorRequestResponse(BaseModel):
    drafted_message: str

class DiscordPayload(BaseModel):
    webhook_url: str
    action_title: str
    action_reason: str
    risk_level: str
    readiness_score: int

class SkillDemand(BaseModel):
    skill: str
    count: int

class VenueIntelligenceResponse(BaseModel):
    total_projects: int
    average_readiness: float
    category_distribution: dict
    most_demanded_skills: List[SkillDemand]
    project_showcase: List[dict]

class BlockerRequest(BaseModel):
    profile: Profile
    current_blocker: str
    build_error: Optional[str] = Field(default="")
    current_winning_probability: int

class BlockerAnalysis(BaseModel):
    severity: str = Field(..., json_schema_extra={"example": "Critical"})
    impact: str = Field(..., json_schema_extra={"example": "Submission blocked."})
    recommended_action: str = Field(..., json_schema_extra={"example": "Fix Vercel deployment before coding further."})
    suggested_mentor: str = Field(..., json_schema_extra={"example": "DevOps Mentor"})
    expected_gain_winning_probability: str = Field(..., json_schema_extra={"example": "55% -> 72%"})
    gain_integer: int = Field(..., json_schema_extra={"example": 17})
    # Strategic blocker details
    blocker_category: Optional[str] = Field(default="", json_schema_extra={"example": "Deployment"})
    root_cause: Optional[str] = Field(default="", json_schema_extra={"example": "Environment variable configuration missing."})
    fix_plan: Optional[List[str]] = Field(default_factory=list, json_schema_extra={"example": ["Verify Vercel Environment Variables", "Add API keys", "Redeploy"]})
    estimated_resolution_effort: Optional[str] = Field(default="", json_schema_extra={"example": "15 minutes"})
    expected_readiness_impact: Optional[str] = Field(default="", json_schema_extra={"example": "65% -> 82%"})
    expected_completion_impact: Optional[str] = Field(default="", json_schema_extra={"example": "58% -> 71%"})

class ChatRequest(BaseModel):
    message: str
    chat_history: List[dict] = Field(default_factory=list)
    profile: dict
    readiness_score: int
    insights: dict

class ChatResponse(BaseModel):
    response: str




