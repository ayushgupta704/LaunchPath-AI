from fastapi import HTTPException
import json
import os
from pathlib import Path
from groq import Groq
from typing import List
from backend.models.schemas import Resource, ContextualResourceRequest
from dotenv import load_dotenv

load_dotenv()
DATA_DIR = Path(__file__).parent.parent / "data"

def get_all_resources() -> List[Resource]:
    try:
        with open(DATA_DIR / "resources.json", "r") as f:
            data = json.load(f)
            return [Resource(**item) for item in data]
    except FileNotFoundError:
        return []

def get_contextual_resources(request: ContextualResourceRequest) -> List[Resource]:
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return []
            
        client = Groq(api_key=api_key)
        all_res = [r.model_dump() for r in get_all_resources()]
        
        prompt = f"""
        Given the Next Best Action: "{request.next_action}" for a project in category "{request.project_category}",
        select the 3 most relevant resources from this list: {json.dumps(all_res)}.
        
        For each resource, provide exactly 3 short bullet points (e.g. "Free tier", "Python Support") explaining why it is recommended specifically for the action "{request.next_action}".
        
        Return ONLY valid JSON matching this schema exactly:
        {{
            "recommended_resources": [
                {{
                    "category": "string",
                    "name": "string",
                    "url": "string",
                    "description": "string",
                    "why_recommended": ["string", "string", "string"]
                }}
            ]
        }}
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful hackathon assistant."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        result_json = json.loads(response.choices[0].message.content)
        return [Resource(**item) for item in result_json.get("recommended_resources", [])]
    except Exception as e:
        print(f"DEBUG [Resource Service Error]: {str(e)}")
        return []

