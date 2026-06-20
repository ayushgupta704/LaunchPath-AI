import os
from fastapi import HTTPException
from groq import Groq
from backend.models.schemas import BlockerRequest, BlockerAnalysis
from dotenv import load_dotenv

load_dotenv()

def generate_fallback_analysis(request: BlockerRequest) -> BlockerAnalysis:
    blocker_text = (request.current_blocker or "").lower()
    error_text = (request.build_error or "").lower()
    combined_text = blocker_text + " " + error_text

    # Default values
    severity = "High"
    impact = "Development or demo flow is blocked by the reported error."
    recommended_action = "Inspect application logs and trace the execution path of the failing component."
    suggested_mentor = "General Technical Mentor"
    blocker_category = "Other"
    root_cause = "An issue occurred that requires context-aware debugging."
    fix_plan = [
        "Analyze error log stack trace to pinpoint the failing line.",
        "Add debug print statements or logger breakpoints locally.",
        "Verify environment dependencies and module versions match.",
        "Consult project documentation or community resources for the error signature."
    ]
    estimated_resolution_effort = "30 minutes"

    # Rule-based matching
    if any(k in combined_text for k in ["vercel", "deploy", "build", "ci/cd", "deployment"]):
        blocker_category = "Deployment"
        severity = "Critical"
        impact = "Vercel builds are failing during the build phase, preventing the application from being deployed publicly."
        root_cause = "A missing environment variable or configuration option is causing the bundler or build command to crash."
        recommended_action = "Configure the missing environment variable in your Vercel Project settings and restart the deployment."
        suggested_mentor = "DevOps Mentor"
        fix_plan = [
            "Go to Vercel Dashboard -> Project Settings -> Environment Variables.",
            "Add the missing environment variable keys and values.",
            "Ensure the build command and directory configurations match your framework.",
            "Re-trigger the deployment or push a new commit to redeploy."
        ]
        estimated_resolution_effort = "10 minutes"
    elif any(k in combined_text for k in ["groq", "api", "key", "token", "rate limit", "429"]):
        blocker_category = "API Integration"
        severity = "High"
        impact = "Core AI services or API queries are failing, disrupting the application's intelligent features."
        root_cause = "API request failed due to missing authorization headers, invalid keys, or hitting rate limits."
        recommended_action = "Verify API credentials in your environment settings and add request fallback safety."
        suggested_mentor = "AI Integration Mentor"
        fix_plan = [
            "Verify the authorization headers and environment keys match the provider requirements.",
            "Implement a retry strategy or rules-based fallback logic in case of external API downtime.",
            "Log the exact raw error response from the API client.",
            "Check usage dashboards to see if token or request rate limits have been exceeded."
        ]
        estimated_resolution_effort = "15 minutes"
    elif any(k in combined_text for k in ["db", "database", "postgres", "sql", "migration", "prisma"]):
        blocker_category = "Database"
        severity = "Critical"
        impact = "The application cannot establish a connection to the data tier, resulting in broken lookups or empty states."
        root_cause = "Database server is unreachable, connection credentials are incorrect, or migrations were not applied."
        recommended_action = "Verify the database connection string and apply outstanding migrations."
        suggested_mentor = "Backend / Database Mentor"
        fix_plan = [
            "Verify host, port, credentials, and SSL settings in your database connection URI.",
            "Ensure the database host is online and accepting incoming connection requests.",
            "Run pending schema migrations locally and push them to the target environment.",
            "Inspect database logs for active connection limits or database syntax errors."
        ]
        estimated_resolution_effort = "20 minutes"
    elif any(k in combined_text for k in ["npm", "package", "dependency", "module", "yarn", "install"]):
        blocker_category = "Dependency/Package"
        severity = "High"
        impact = "The project cannot run or build locally because required modules or packages are missing."
        root_cause = "Package lock mismatch or required node package is not declared in package.json."
        recommended_action = "Verify dependency version ranges and install missing npm packages."
        suggested_mentor = "DevOps Mentor"
        fix_plan = [
            "Run npm install or yarn install to rebuild node_modules.",
            "Verify all imported packages are explicitly declared in package.json dependencies.",
            "Check node engine and npm version limits in project configuration.",
            "Delete package-lock.json/yarn.lock and node_modules, then perform clean installation."
        ]
        estimated_resolution_effort = "15 minutes"
    elif any(k in combined_text for k in ["css", "style", "align", "overlap", "layout", "flex", "grid", "font"]):
        blocker_category = "Styling/UI"
        severity = "Medium"
        impact = "Visual alignment issues, layout shifts, or overlapping components degrade user experience."
        root_cause = "CSS margins, positioning coordinates, or display constraints are conflicting."
        recommended_action = "Inspect element layout properties in browser DevTools to solve positioning conflicts."
        suggested_mentor = "Frontend / UI Mentor"
        fix_plan = [
            "Use browser element inspector (F12) to audit margins, flexboxes, and sizing.",
            "Confirm container wrapper elements have correct relative/absolute positioning context.",
            "Verify fonts are loaded successfully and layout adjustments handle text wrapping.",
            "Ensure responsive viewport overrides behave correctly on mobile layouts."
        ]
        estimated_resolution_effort = "15 minutes"

    # Probability calculations
    gain_integer = 15 if severity in ["Critical", "High"] else 10
    prob = request.current_winning_probability
    expected_gain_winning_probability = f"{prob}% -> {min(prob + gain_integer, 95)}%"
    
    # Mocking readiness/completion jumps based on baseline
    expected_readiness_impact = f"{min(prob + 5, 80)}% -> {min(prob + 5 + gain_integer, 95)}%"
    expected_completion_impact = f"{min(prob, 75)}% -> {min(prob + gain_integer, 90)}%"

    return BlockerAnalysis(
        severity=severity,
        impact=impact,
        recommended_action=recommended_action,
        suggested_mentor=suggested_mentor,
        expected_gain_winning_probability=expected_gain_winning_probability,
        gain_integer=gain_integer,
        blocker_category=blocker_category,
        root_cause=root_cause,
        fix_plan=fix_plan,
        estimated_resolution_effort=estimated_resolution_effort,
        expected_readiness_impact=expected_readiness_impact,
        expected_completion_impact=expected_completion_impact
    )

def analyze_blocker(request: BlockerRequest) -> BlockerAnalysis:
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("DEBUG [Blocker Service Warning]: GROQ_API_KEY not found. Falling back to local rules-based engine.")
            return generate_fallback_analysis(request)
            
        client = Groq(api_key=api_key)
        
        prompt = f"""
        Act as the ultimate AI Hackathon Project Manager and DevOps Architect.
        Your goal is to perform a detailed Blocker Intelligence analysis on a blocker entered by the builder.
        
        BUILDER PROFILE:
        - Project Category: {request.profile.project_category}
        - Description: {request.profile.project_description}
        - Tech Stack: {", ".join(request.profile.tech_stack)}
        - Current Project Stage: {request.profile.current_stage}
        
        BLOCKER DETAILS:
        - Current Blocker: "{request.current_blocker}"
        - Build Error Logs: "{request.build_error if request.build_error else 'No logs provided'}"
        
        CURRENT PROJECT STATE:
        - Current Winning Probability: {request.current_winning_probability}%
        
        INSTRUCTIONS FOR OUTPUT:
        1. "severity": Determine the severity (Critical, High, Medium, Low). If the blocker prevents deployment, a build, or recording the video near a deadline, it is Critical or High.
        2. "impact": Explain what is blocked (e.g. "Submission blocked", "Core demo blocked", "Minor styling delay").
        3. "recommended_action": Give a clear, actionable instructions on what they should do next to fix the blocker. Keep it concise.
        4. "suggested_mentor": Identify the specific mentor type needed (e.g., DevOps Mentor, Frontend/UI Mentor, AI Integration Mentor).
        5. "expected_gain_winning_probability": Calculate a projected jump in winning probability once resolved (e.g. "{request.current_winning_probability}% -> {min(request.current_winning_probability + 15, 95)}%").
        6. "gain_integer": The integer value of the improvement (e.g., if it jumps from 55% to 72%, the gain_integer is 17). Ensure it aligns with the expected gain string.
        7. "blocker_category": The high-level category of the blocker (e.g., Deployment, Database, Authentication, API Integration, Dependency/Package, Styling/UI, Other).
        8. "root_cause": Clear explanation of why this error is occurring based on the description and error logs.
        9. "fix_plan": An ordered list of 3-5 concrete steps to resolve the blocker.
        10. "estimated_resolution_effort": Estimated time to fix, e.g., "15 minutes" or "1 hour".
        11. "expected_readiness_impact": Calculate a projected change in readiness score once fixed, e.g. "60% -> 75%".
        12. "expected_completion_impact": Calculate a projected change in completion probability once fixed, e.g. "50% -> 68%".
        
        Return ONLY valid JSON matching this exact schema:
        {BlockerAnalysis.model_json_schema()}
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful hackathon assistant. You output only structured JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        return BlockerAnalysis.model_validate_json(response.choices[0].message.content)
    except Exception as e:
        print(f"DEBUG [Blocker Service Warning]: Groq call failed ({str(e)}). Falling back to local rules-based engine.")
        return generate_fallback_analysis(request)
