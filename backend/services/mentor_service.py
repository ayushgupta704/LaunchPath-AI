import os
from fastapi import HTTPException
from groq import Groq
from backend.models.schemas import MentorRequest, MentorRequestResponse
from dotenv import load_dotenv

load_dotenv()

def generate_fallback_message(request: MentorRequest) -> MentorRequestResponse:
    mentor_name = request.mentor_name
    builder_name = request.profile.name
    project_category = request.profile.project_category
    blocker = request.blocker_description
    
    drafted = f"Hi {mentor_name}! I'm {builder_name}, working on a {project_category} project. We are currently stuck on: '{blocker}'. Since you have expertise in this area, we'd really appreciate your guidance. Would you be able to swing by our table for 5-10 minutes to help us debug?"
    return MentorRequestResponse(drafted_message=drafted)

def draft_mentor_message(request: MentorRequest) -> MentorRequestResponse:
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("DEBUG [Mentor Service Warning]: GROQ_API_KEY not found. Falling back to local rules-based engine.")
            return generate_fallback_message(request)
            
        client = Groq(api_key=api_key)
        
        prompt = f"""
        Act as an elite YC-style hackathon writing assistant. 
        Your task is to draft a highly professional, polite, and extremely concise request message from a builder to a hackathon mentor.
        
        BUILDER PROFILE:
        - Name: {request.profile.name}
        - Category: {request.profile.project_category}
        - Description: {request.profile.project_description}
        - Tech Stack: {", ".join(request.profile.tech_stack)}
        - Venue Table/Location: Lounge B, Table 12 (Use this as their contact location)
        
        MENTOR TO MESSAGE:
        - Name: {request.mentor_name}
        - Expertise: {", ".join(request.mentor_expertise)}
        
        BUILDER'S blocker:
        "{request.blocker_description}"
        
        WRITING INSTRUCTIONS:
        1. Greet {request.mentor_name} warmly but professionally.
        2. Briefly introduce {request.profile.name} and the project.
        3. Explain the specific blocker and why {request.mentor_name}'s expertise is a perfect fit to resolve it.
        4. Make it clear and actionable. Keep it under 4 sentences total.
        5. Ask if they can swing by their table for 5-10 minutes.
        
        Return ONLY valid JSON matching this schema:
        {{
            "drafted_message": "string"
        }}
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful hackathon assistant. You output only structured JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        return MentorRequestResponse.model_validate_json(response.choices[0].message.content)
    except Exception as e:
        print(f"DEBUG [Mentor Service Warning]: Groq call failed ({str(e)}). Falling back to local rules-based engine.")
        return generate_fallback_message(request)
