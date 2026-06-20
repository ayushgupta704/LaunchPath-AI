from fastapi import HTTPException
import os
from pathlib import Path
from groq import Groq
import json
from backend.models.schemas import ActionRequest, NextBestAction
from dotenv import load_dotenv

load_dotenv()

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

def get_next_best_action(request: ActionRequest) -> NextBestAction:
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="GROQ_API_KEY not found in environment")
            
        client = Groq(api_key=api_key)
        
        with open(PROMPTS_DIR / "action_prompt.txt", "r") as f:
            prompt_template = f.read()

        prompt = prompt_template.format(
            profile=request.profile.model_dump_json(),
            progress=request.progress.model_dump_json(),
            deadline_hours=request.deadline_hours
        )

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": f"You are a helpful assistant. You must output ONLY valid JSON matching this exact schema: {NextBestAction.model_json_schema()}"},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        return NextBestAction.model_validate_json(response.choices[0].message.content)
    except Exception as e:
        print(f"DEBUG [Action Service Error]: {str(e)}")
        if "429" in str(e):
            raise HTTPException(status_code=429, detail="AI Rate Limit Exceeded. Please wait a moment.")
        raise HTTPException(status_code=500, detail=f"Groq Action Service Error: {str(e)}")

