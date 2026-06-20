import os
from groq import Groq

def query_chatbot(message: str, chat_history: list, profile: dict, readiness_score: int, insights: dict) -> str:
    """
    Answers user queries contextually based on their hackathon project profile,
    readiness score, and strategist insights. Falls back to a local rules-based engine on Groq TPD rate limits.
    """
    # 1. Attempt Groq Completion
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not configured")
            
        client = Groq(api_key=api_key)
        
        # Inject context about project and current strategist insights
        system_context = f"""
        You are "Builder Compass AI", an expert YC-style hackathon coach and strategist.
        You have direct access to the builder's profile, readiness metrics, and current strategy.
        
        BUILDER PROJECT CONTEXT:
        - Builder Name: {profile.get('name', 'Builder')}
        - Experience Level: {profile.get('experience_level', 'Intermediate')}
        - Project Category: {profile.get('project_category', 'Software')}
        - Goal: {profile.get('goal', 'Win Hackathon')}
        - Tech Stack: {", ".join(profile.get('tech_stack', []))}
        - Current Stage: {profile.get('current_stage', 'Idea')}
        - Readiness Score: {readiness_score}%
        
        CURRENT AI STRATEGY:
        - Next Best Action: {insights.get('next_best_action', {}).get('action', 'N/A')}
        - Rationale: {insights.get('next_best_action', {}).get('reason', 'N/A')}
        - Strategic Risk: {insights.get('builder_strategy', {}).get('biggest_risk', 'N/A')}
        - Scope Cuts: {", ".join(insights.get('scope_analysis', {}).get('recommended_cuts', []))}
        - Missing Skills: {", ".join(insights.get('skill_gap_analysis', {}).get('missing_skills', []))}
        
        CONVERSATION GUIDELINES:
        - Always begin your response with a brief `🧠 **Agent Thought Trace:**` block detailing 2-3 step-by-step thinking items (enclosed in asterisks, e.g. `▸ *Analyzing tech stack...*`) before outputting your actual reply.
        - Example:
          🧠 **Agent Thought Trace:**
          ▸ *Retrieving builder profile...*
          ▸ *Inspecting current strategic risk context...*
          ▸ *Formulating optimal deployment guidance...*
          ▸ *Complete.*
        - After the trace, write your actual coaching response.
        - Be brief, encouraging, highly strategic, and direct (like a YC partner).
        - Focus on helping the builder finish their MVP and deploy.
        - Answer technical or coding questions concisely.
        - Keep the coaching response under 3-4 sentences unless code is requested.
        """
        
        messages = [{"role": "system", "content": system_context}]
        
        # Append recent history (up to last 6 messages for token efficiency)
        for msg in chat_history[-6:]:
            messages.append({"role": msg["role"], "content": msg["content"]})
            
        # Append user message
        messages.append({"role": "user", "content": message})
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            max_tokens=600,
            temperature=0.7
        )
        return response.choices[0].message.content
        
    except Exception as e:
        # 2. Local Contextual Answering Fallback (On rate-limiting/token limits)
        msg_lower = message.lower()
        
        nba_action = insights.get('next_best_action', {}).get('action', 'Deploy MVP')
        nba_reason = insights.get('next_best_action', {}).get('reason', 'Deployment is the final pending milestone.')
        biggest_risk = insights.get('builder_strategy', {}).get('biggest_risk', 'Deployment is missing.')
        cuts = insights.get('scope_analysis', {}).get('recommended_cuts', [])
        
        if "next" in msg_lower or "do now" in msg_lower or "action" in msg_lower:
            return f"Your next best action is **{nba_action}**. {nba_reason} It is highly recommended to complete this task immediately to unblock your submission."
            
        if "risk" in msg_lower or "threat" in msg_lower or "fail" in msg_lower:
            return f"Your primary strategic risk right now is: **{biggest_risk}**. Ensure you address this blocker to improve your readiness score."
            
        if "cut" in msg_lower or "scope" in msg_lower or "remove" in msg_lower:
            if cuts:
                return f"To save time and meet the deadline, consider cutting: **{', '.join(cuts)}**. Rationale: {insights.get('scope_analysis', {}).get('reason', 'Focus on core functionality.')}"
            else:
                return "Your scope looks clean! Focus on finalizing and deploying your core features."
                
        if "deploy" in msg_lower or "vercel" in msg_lower or "render" in msg_lower:
            return "For deployment, I recommend setting up a basic Vercel dashboard connection for frontends or Railway/Render for Python backends. Make sure you set your env variables!"
            
        if "help" in msg_lower or "pitch" in msg_lower or "demo" in msg_lower:
            return "To prepare for your pitch, practice a 2-minute walkthrough showing: 1. The problem, 2. The solution, 3. The technical AI complexity. Make sure your live URL is working!"

        # Default rules fallback response
        return f"Greetings! As your AI Strategist, I suggest focusing on your next best action: **{nba_action}**. Let me know if you need help with technical blockers, scope cuts, or pitching!"
