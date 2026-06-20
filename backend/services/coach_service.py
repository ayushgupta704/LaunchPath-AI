from fastapi import HTTPException
import os
from groq import Groq
from backend.models.schemas import ActionRequest, SuccessFactors
from dotenv import load_dotenv

load_dotenv()

def generate_success_factors(request: ActionRequest) -> SuccessFactors:
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
             raise HTTPException(status_code=500, detail="GROQ_API_KEY not found")
             
        client = Groq(api_key=api_key)
        
        prompt = f"""
        Act as a strict, visionary Hackathon Coach (think Paul Graham from Y Combinator). 
        You are coaching a team at the "Agentic AI Build Week" (Jul 8-12 in Ho Chi Minh City). 
        Analyze this project based on the event's 5-day rhythm (Enable -> Integrate -> Design -> Build -> Demo).
        
        Project Category: {request.profile.project_category}
        Hours Left to Demo Day: {request.deadline_hours}
        Progress: {request.progress.model_dump_json()}
        
        1. Identify the 'largest_gap' (e.g. "Deployment").
        2. Identify the 'expected_impact' if they fix it (e.g. "High").
        3. Provide 3 short 'why_it_matters' bullet points explaining the specific downstream consequences of this gap.
        4. Provide blunt coaching advice.
        5. Provide a 'timeline_prediction' estimating how long the remaining uncompleted tasks will take.
        
        Return ONLY valid JSON matching exactly this schema:
        {SuccessFactors.model_json_schema()}
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a Hackathon Coach."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        return SuccessFactors.model_validate_json(response.choices[0].message.content)
    except Exception as e:
        print(f"DEBUG [Coach Service Error]: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate success factors.")
