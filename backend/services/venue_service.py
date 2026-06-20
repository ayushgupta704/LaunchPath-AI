import json
from pathlib import Path
from collections import Counter
from backend.models.schemas import VenueIntelligenceResponse, SkillDemand

DATA_DIR = Path(__file__).parent.parent / "data"

def get_venue_intelligence() -> VenueIntelligenceResponse:
    try:
        pool_path = DATA_DIR / "builder_pool.json"
        if not pool_path.exists():
            return VenueIntelligenceResponse(
                total_projects=0,
                average_readiness=0.0,
                category_distribution={},
                most_demanded_skills=[],
                project_showcase=[]
            )
            
        with open(pool_path, "r") as f:
            teams = json.load(f)
            
        if not teams:
            return VenueIntelligenceResponse(
                total_projects=0,
                average_readiness=0.0,
                category_distribution={},
                most_demanded_skills=[],
                project_showcase=[]
            )
            
        # 1. Total projects
        total = len(teams)
        
        # 2. Average readiness
        avg_readiness = sum(t.get("current_readiness", 0) for t in teams) / total
        
        # 3. Category distribution
        categories = [t.get("category", "General") for t in teams]
        category_counts = dict(Counter(categories))
        
        # 4. Most demanded skills
        skills_needed = []
        for t in teams:
            skills_needed.extend(t.get("needed_skills", []))
        skill_counts = Counter(skills_needed)
        most_demanded = [
            SkillDemand(skill=skill, count=count)
            for skill, count in skill_counts.most_common(5)
        ]
        
        return VenueIntelligenceResponse(
            total_projects=total,
            average_readiness=round(avg_readiness, 1),
            category_distribution=category_counts,
            most_demanded_skills=most_demanded,
            project_showcase=teams
        )
    except Exception as e:
        print(f"DEBUG [Venue Service Error]: {str(e)}")
        return VenueIntelligenceResponse(
            total_projects=0,
            average_readiness=0.0,
            category_distribution={},
            most_demanded_skills=[],
            project_showcase=[]
        )
