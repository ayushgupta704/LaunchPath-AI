from fastapi import HTTPException
import json
import os
from pathlib import Path
from groq import Groq
from backend.models.schemas import Profile, WorkshopRecommendation
from dotenv import load_dotenv

load_dotenv()

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"
DATA_DIR = Path(__file__).parent.parent / "data"

def get_all_workshops():
    with open(DATA_DIR / "workshops.json", "r") as f:
        return json.load(f)

def recommend_workshops(profile: Profile) -> WorkshopRecommendation:
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="GROQ_API_KEY not found in environment")
            
        client = Groq(api_key=api_key)
        
        with open(PROMPTS_DIR / "workshop_prompt.txt", "r") as f:
            prompt_template = f.read()

        workshops = get_all_workshops()
        
        prompt = f"""
        Given the following builder profile, recommend workshops from this list: {json.dumps(workshops)}.
        Builder Profile: {profile.model_dump_json()}
        
        For each workshop, provide an 'expected_benefit' string (e.g., "Improves agent design for your current project.")
        AND an 'expected_impact' string (e.g., "High", "Medium", "Low").
        Categorize into must_attend, recommended, and skip.
        Return ONLY valid JSON matching this exact schema: {WorkshopRecommendation.model_json_schema()}
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": f"You are a helpful assistant. You must output ONLY valid JSON matching this exact schema: {WorkshopRecommendation.model_json_schema()}"},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        return WorkshopRecommendation.model_validate_json(response.choices[0].message.content)
    except Exception as e:
        print(f"DEBUG [Workshop Service Warning]: Groq call failed ({str(e)}). Falling back to local rules-based engine.")
        
        # Load local workshop dataset
        workshops = get_all_workshops()
        
        # Set default values for schema compatibility
        for w in workshops:
            w['expected_benefit'] = "Learn key concepts related to your project goals."
            w['expected_impact'] = "High"
            
        must_attend = []
        recommended = []
        skip = []
        
        # Parse builder tech-stack and project category
        stack_lower = [s.strip().lower() for s in (profile.tech_stack or [])]
        category_lower = (profile.project_category or "").lower()
        
        for w in workshops:
            wid = w['id']
            topics_lower = [t.lower() for t in w['topics']]
            
            # Default values
            w['expected_benefit'] = f"Learn key practices for {w['title']}."
            w['expected_impact'] = "Medium"
            
            is_must = False
            is_skip = False
            
            # Universal Must Attends (Pitch prep & Showcase)
            if wid in ['w5', 'w9']:
                is_must = True
                w['expected_impact'] = "High"
                w['expected_benefit'] = "Critical prep work for final project presentations and judging criteria."
                
            # Stack Matches
            for topic in topics_lower:
                if topic in stack_lower:
                    is_must = True
                    w['expected_impact'] = "High"
                    w['expected_benefit'] = f"Deepen your stack expertise with active training in {topic} integration."
                    
            # Cloud Provider Conflicts
            if 'aws' in topics_lower and any(x in stack_lower for x in ['gcp', 'google']):
                is_skip = True
            elif 'gcp' in topics_lower and any(x in stack_lower for x in ['aws', 'bedrock']):
                is_skip = True
                
            # Classify
            if is_must:
                must_attend.append(w)
            elif is_skip:
                skip.append(w)
            else:
                recommended.append(w)

        # Default fallback safety: ensure Pitching (w5) is in must_attend
        if not must_attend:
            for w in workshops:
                if w['id'] == 'w5':
                    if w in recommended:
                        recommended.remove(w)
                    must_attend.append(w)

        return WorkshopRecommendation(
            must_attend=must_attend,
            recommended=recommended,
            skip=skip
        )

