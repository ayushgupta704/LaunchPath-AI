import streamlit as st
import httpx
import json
import time
import textwrap

import os

# Configuration
BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

def render_html(html_content: str):
    clean_lines = [line.strip() for line in html_content.splitlines() if line.strip()]
    st.markdown("".join(clean_lines), unsafe_allow_html=True)

st.set_page_config(
    page_title="AI Hackathon Strategist",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for modern look
st.markdown('<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">', unsafe_allow_html=True)
st.markdown("""<style>
/* Global Reset & Base Styling */
html, body, [data-testid="stAppViewContainer"] {
font-family: 'Inter', sans-serif !important;
background-color: #0b1120 !important;
color: #f8fafc !important;
}
.main {
background-color: #0b1120 !important;
}
[data-testid="stHeader"] {
background-color: #0b1120 !important;
}

/* Left Sidebar Overrides */
[data-testid="stSidebar"] {
background-color: #0f172a !important;
border-right: 1px solid #1e293b !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
color: #f8fafc !important;
}

/* Streamlit Cards & Metrics */
[data-testid="stMetric"], .stMetric {
background-color: rgba(15, 23, 42, 0.7) !important;
border: 1px solid #1e293b !important;
border-radius: 16px !important;
padding: 20px !important;
box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
}
[data-testid="stMetricValue"] > div {
color: #22d3ee !important;
font-weight: 800 !important;
font-size: 1.85rem !important;
}
[data-testid="stMetricLabel"] > div {
color: #94a3b8 !important;
font-weight: 600 !important;
font-size: 0.95rem !important;
}

/* Interactive Timeline Design */
.timeline-container {
display: flex;
justify-content: space-between;
align-items: center;
margin-bottom: 25px;
background-color: rgba(15, 23, 42, 0.7) !important;
padding: 20px;
border-radius: 16px;
border: 1px solid #1e293b;
box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}
.timeline-step {
display: flex;
flex-direction: column;
align-items: center;
flex: 1;
position: relative;
}
.timeline-step:not(:last-child)::after {
content: '';
position: absolute;
top: 18px;
left: 50%;
width: 100%;
height: 3px;
background-color: #1e293b;
z-index: 1;
}
.timeline-dot {
width: 36px;
height: 36px;
border-radius: 50%;
background-color: #1e293b;
display: flex;
align-items: center;
justify-content: center;
font-size: 14px;
font-weight: 800;
color: #94a3b8;
z-index: 2;
transition: all 0.3s ease;
}
.timeline-step.active .timeline-dot {
background-color: #10b981;
color: white;
box-shadow: 0 0 12px rgba(16, 185, 129, 0.4);
}
.timeline-label {
margin-top: 8px;
font-size: 0.85em;
font-weight: 600;
color: #94a3b8;
}
.timeline-step.active .timeline-label {
color: #10b981;
font-weight: 800;
}

/* Interactive Venue Map */
.venue-map {
display: grid;
grid-template-columns: repeat(4, 1fr);
grid-gap: 12px;
padding: 20px;
background-color: #0f172a;
border-radius: 16px;
color: white;
border: 1px solid #1e293b;
margin-bottom: 20px;
}
.zone {
padding: 20px;
border-radius: 10px;
text-align: center;
background-color: #1e293b;
border: 1px solid #334155;
font-weight: 600;
font-size: 0.9em;
transition: all 0.3s ease;
box-shadow: inset 0 2px 4px rgba(0,0,0,0.3);
}
.zone.highlight {
background-color: #10b981;
border: 2px solid #34d399;
color: white;
box-shadow: 0 0 15px rgba(52, 211, 153, 0.4);
animation: pulse 2s infinite;
}
@keyframes pulse {
0% { transform: scale(1); }
50% { transform: scale(1.02); }
100% { transform: scale(1); }
}
.hero-card {
background-color: rgba(15, 23, 42, 0.7);
padding: 25px;
border-radius: 16px;
border: 1px solid #1e293b;
margin-bottom: 20px;
}
.block-container {
padding-top: 2rem;
padding-bottom: 7rem !important;
}
hr {
margin-top: 2rem;
margin-bottom: 2rem;
border-color: #1e293b;}/* Float the popover chatbot button to the bottom-right corner */
.st-key-copilot_popover, [data-testid="stPopover"], .stPopover {
    position: fixed !important;
    bottom: 24px !important;
    right: 24px !important;
    width: 290px !important;
    height: 64px !important;
    left: auto !important;
    top: auto !important;
    z-index: 999999 !important;
}
/* Style the popover button to be a sleek, modern pill-shaped premium copilot button */
.st-key-copilot_popover button, [data-testid="stPopover"] button, .stPopover button {
    border-radius: 9999px !important;
    width: 100% !important;
    height: 100% !important;
    padding: 16px 20px !important;
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: flex-start !important;
    background: rgba(15, 18, 30, 0.72) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    backdrop-filter: blur(24px) !important;
    -webkit-backdrop-filter: blur(24px) !important;
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5) !important;
    transition: all 250ms ease !important;
    cursor: pointer !important;
    animation: breathing-glow 6s infinite ease-in-out !important;
}
/* Premium Sparkles Icon on the left */
.st-key-copilot_popover button::before, [data-testid="stPopover"] button::before, .stPopover button::before {
    content: "" !important;
    display: inline-block !important;
    width: 22px !important;
    height: 22px !important;
    margin-right: 12px !important;
    flex-shrink: 0 !important;
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%2360a5fa'><path d='M12,2L14.8,7.6L20.4,10.4L14.8,13.2L12,18.8L9.2,13.2L3.6,10.4L9.2,7.6L12,2M19,1L19.7,3L21.7,3.7L19.7,4.4L19,6.4L18.3,4.4L16.3,3.7L18.3,3L19,1M6,17L6.7,19L8.7,19.7L6.7,20.4L6,22.4L5.3,20.4L3.3,19.7L5.3,19L6,17Z'/></svg>") !important;
    background-size: contain !important;
    background-repeat: no-repeat !important;
    background-position: center !important;
    animation: sparkles-float 3s infinite ease-in-out !important;
}
/* Center text formatting (Title) */
.st-key-copilot_popover button div[data-testid="stMarkdownContainer"] p, [data-testid="stPopover"] button div[data-testid="stMarkdownContainer"] p, .stPopover button div[data-testid="stMarkdownContainer"] p {
    margin: 0 !important;
    padding: 0 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    color: #f8fafc !important;
    line-height: 1.25 !important;
    display: flex !important;
    flex-direction: column !important;
    text-align: left !important;
}
/* Subtitle inside the button wrapper */
.st-key-copilot_popover button div[data-testid="stMarkdownContainer"] p::after, [data-testid="stPopover"] button div[data-testid="stMarkdownContainer"] p::after, .stPopover button div[data-testid="stMarkdownContainer"] p::after {
    content: "Your Hackathon Copilot" !important;
    font-size: 11px !important;
    font-weight: 400 !important;
    color: #94a3b8 !important;
    opacity: 0.8 !important;
    margin-top: 1px !important;
    line-height: 1.2 !important;
}
/* Premium Chevron Icon on the right */
.st-key-copilot_popover button::after, [data-testid="stPopover"] button::after, .stPopover button::after {
    content: "" !important;
    display: inline-block !important;
    width: 14px !important;
    height: 14px !important;
    margin-left: auto !important;
    flex-shrink: 0 !important;
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2394a3b8' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'><polyline points='9 18 15 12 9 6'></polyline></svg>") !important;
    background-size: contain !important;
    background-repeat: no-repeat !important;
    background-position: center !important;
    transition: transform 250ms ease !important;
}
/* Hover State enhancements */
.st-key-copilot_popover button:hover, [data-testid="stPopover"] button:hover, .stPopover button:hover {
    transform: scale(1.03) translateY(-2px) !important;
    box-shadow: 0 12px 50px rgba(0, 0, 0, 0.6), 0 0 25px rgba(96, 165, 250, 0.25) !important;
    border-color: rgba(255, 255, 255, 0.22) !important;
    background: rgba(25, 30, 52, 0.85) !important;
    border-color: rgba(255, 255, 255, 0.22) !important;
    animation-play-state: paused !important; /* Pause breathing animation on hover */
}
.st-key-copilot_popover button:hover::after, [data-testid="stPopover"] button:hover::after, .stPopover button:hover::after {
    transform: translateX(4px) !important;
}
.st-key-copilot_popover button:active, [data-testid="stPopover"] button:active, .stPopover button:active {
    transform: scale(0.98) translateY(0) !important;
}
/* Command Center Dialog Box positioning and styling */
[data-testid="stPopoverBody"], .stPopoverBody, div[data-testid="stPopoverBody"], div.stPopoverBody {
    position: fixed !important;
    bottom: 100px !important;
    right: 24px !important;
    left: auto !important;
    top: auto !important;
    width: 380px !important;
    max-width: 90vw !important;
    height: 520px !important;
    min-height: 520px !important;
    max-height: 520px !important;
    background-color: rgba(10, 12, 22, 0.88) !important;
    backdrop-filter: blur(30px) !important;
    -webkit-backdrop-filter: blur(30px) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 24px !important;
    box-shadow: 0 25px 80px rgba(0, 0, 0, 0.6) !important;
    padding: 20px !important;
    display: flex !important;
    flex-direction: column !important;
    animation: popover-appear 250ms cubic-bezier(0.34, 1.56, 0.64, 1) forwards !important;
    transform-origin: bottom right !important;
    z-index: 999999 !important;
}

/* AI Orb animation inside the popover header */
.copilot-header {
    display: flex;
    align-items: center;
    font-size: 16px;
    font-weight: 600;
    color: #f8fafc;
    gap: 8px;
    font-family: 'Inter', sans-serif;
    margin-top: -5px;
}
.copilot-orb-wrapper {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
}
.copilot-orb {
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: linear-gradient(135deg, #a78bfa, #60a5fa, #34d399);
    filter: drop-shadow(0 0 4px rgba(96, 165, 250, 0.6));
    animation: orb-glowing 3s infinite linear;
}
@keyframes orb-glowing {
    0% { transform: rotate(0deg) scale(1); filter: drop-shadow(0 0 2px rgba(96, 165, 250, 0.5)); }
    50% { transform: rotate(180deg) scale(1.15); filter: drop-shadow(0 0 8px rgba(167, 139, 250, 0.8)); }
    100% { transform: rotate(360deg) scale(1); filter: drop-shadow(0 0 2px rgba(96, 165, 250, 0.5)); }
}
.copilot-subtitle {
    font-size: 11px;
    color: #94a3b8;
    opacity: 0.7;
    margin-left: 28px;
    margin-top: -2px;
    font-family: 'Inter', sans-serif;
}
.copilot-close {
    font-size: 20px;
    color: #475569;
    cursor: pointer;
    text-align: right;
    transition: color 0.2s ease;
    margin-top: -8px;
}
.copilot-close:hover {
    color: #f1f5f9;
}
.copilot-divider {
    height: 1px;
    background: rgba(255, 255, 255, 0.06);
    margin: 12px 0;
}
.welcome-title {
    font-size: 14px;
    font-weight: 500;
    color: #94a3b8;
    margin-bottom: 12px;
    font-family: 'Inter', sans-serif;
}

/* Premium Card Elements inside Chat History */
.copilot-card {
    background: rgba(30, 41, 59, 0.35) !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
    border-radius: 12px !important;
    padding: 14px !important;
    margin-bottom: 10px !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
}
.card-critical {
    border-left: 4px solid #f87171 !important;
}
.card-warning {
    border-left: 4px solid #fb923c !important;
}
.card-success {
    border-left: 4px solid #4ade80 !important;
}
.card-info {
    border-left: 4px solid #60a5fa !important;
}
.card-header {
    font-size: 11px;
    font-weight: 700;
    margin-bottom: 4px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.card-critical .card-header { color: #f87171; }
.card-warning .card-header { color: #fb923c; }
.card-success .card-header { color: #4ade80; }
.card-info .card-header { color: #60a5fa; }

.card-title {
    font-size: 14px;
    font-weight: 600;
    color: #f1f5f9;
    margin-bottom: 8px;
}
.card-body {
    font-size: 12.5px;
    color: #cbd5e1;
    line-height: 1.55;
}
.card-body a {
    color: #60a5fa !important;
    text-decoration: none !important;
    font-weight: 600 !important;
}
.card-body a:hover {
    text-decoration: underline !important;
}

/* Command Item Buttons inside the AI Command Center */
[data-testid="stPopoverBody"] button, .stPopoverBody button {
    border-radius: 12px !important;
    padding: 12px 16px !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    background-color: rgba(255, 255, 255, 0.02) !important;
    color: #cbd5e1 !important;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    text-align: left !important;
    justify-content: flex-start !important;
    margin-bottom: 6px !important;
}
[data-testid="stPopoverBody"] button:hover, .stPopoverBody button:hover {
    border-color: rgba(96, 165, 250, 0.3) !important;
    color: #60a5fa !important;
    background-color: rgba(96, 165, 250, 0.08) !important;
    transform: translateX(4px) !important;
}

/* Style Streamlit Chat Messages to look like premium cards */
div[data-testid="stChatMessage"] {
    background-color: rgba(255, 255, 255, 0.015) !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    border-radius: 12px !important;
    padding: 12px !important;
    margin-bottom: 8px !important;
}
/* Form styles inside the popover (no sticky bottom bar!) */
[data-testid="stPopoverBody"] [data-testid="stForm"], .stPopoverBody [data-testid="stForm"] {
    border: none !important;
    padding: 0 !important;
    background: transparent !important;
    margin-top: 10px !important;
}
[data-testid="stPopoverBody"] [data-testid="stForm"] [data-testid="stTextInput"], .stPopoverBody [data-testid="stForm"] [data-testid="stTextInput"] {
    background-color: rgba(15, 18, 30, 0.8) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 12px !important;
    padding: 2px !important;
}
[data-testid="stPopoverBody"] [data-testid="stForm"] [data-testid="stTextInput"] input, .stPopoverBody [data-testid="stForm"] [data-testid="stTextInput"] input {
    color: #f1f5f9 !important;
    font-size: 0.85rem !important;
    background: transparent !important;
    border: none !important;
}
[data-testid="stPopoverBody"] [data-testid="stForm"] button, .stPopoverBody [data-testid="stForm"] button {
    border-radius: 12px !important;
    background-color: #60a5fa !important;
    color: #0f172a !important;
    font-weight: 600 !important;
    border: none !important;
    padding: 10px 16px !important;
    transition: all 0.2s ease !important;
}
[data-testid="stPopoverBody"] [data-testid="stForm"] button:hover, .stPopoverBody [data-testid="stForm"] button:hover {
    background-color: #93c5fd !important;
    box-shadow: 0 0 12px rgba(147, 197, 253, 0.4) !important;
    transform: scale(1.02) !important;
}

/* Animations */
@keyframes breathing-glow {
    0% {
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5), 0 0 12px rgba(96, 165, 250, 0.08) !important;
        border-color: rgba(255, 255, 255, 0.08) !important;
    }
    50% {
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5), 0 0 24px rgba(96, 165, 250, 0.25) !important;
        border-color: rgba(255, 255, 255, 0.16) !important;
    }
    100% {
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5), 0 0 12px rgba(96, 165, 250, 0.08) !important;
        border-color: rgba(255, 255, 255, 0.08) !important;
    }
}
@keyframes sparkles-float {
    0% {
        transform: translateY(0) scale(1) rotate(0deg);
        filter: drop-shadow(0 0 0px rgba(96, 165, 250, 0));
        opacity: 0.85;
    }
    50% {
        transform: translateY(-2px) scale(1.1) rotate(15deg);
        filter: drop-shadow(0 0 4px rgba(96, 165, 250, 0.5));
        opacity: 1;
    }
    100% {
        transform: translateY(0) scale(1) rotate(0deg);
        filter: drop-shadow(0 0 0px rgba(96, 165, 250, 0));
        opacity: 0.85;
    }
}
@keyframes popover-appear {
    0% {
        opacity: 0;
        transform: translateY(15px) scale(0.95);
    }
    100% {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}
</style>""", unsafe_allow_html=True)

def get_profile():
    try:
        response = httpx.get(f"{BASE_URL}/profile")
        if response.status_code == 200:
            return response.json()
    except Exception:
        return None


if st.sidebar.button("Reset Profile & Start Over"):
    try:
        httpx.delete(f"{BASE_URL}/profile")
        st.rerun()
    except:
        pass

profile = get_profile()

if not profile:
    st.title("🚀 Builder Onboarding")
    st.info("Tell us about your project to generate your custom AI strategy.")
    
    with st.form("onboarding_form"):
        st.subheader("You")
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Name", placeholder="Alice Builder")
            skills = st.text_input("Your Skills", placeholder="Python, React, AI")
        with col2:
            team_size = st.number_input("Team Size", min_value=1, value=1)
            exp = st.selectbox("Experience Level", ["Beginner", "Intermediate", "Advanced"])
        
        st.subheader("Your Project")
        goal = st.text_input("Goal", placeholder="Win Hackathon")
        category = st.text_input("Project Category", placeholder="Agentic AI SaaS")
        desc = st.text_area("Project Description", placeholder="An autonomous AI agent that writes code.")
        features = st.text_area("Planned Features (Comma-separated)", placeholder="Auth, Dashboard, AI Generation Engine, Billing")
        stack = st.text_area("Tech Stack (Comma-separated)", placeholder="React, FastAPI, Groq, Postgres")
        stage = st.selectbox("Current Stage", ["Idea", "MVP", "Deployment", "Polishing"])
        
        submit = st.form_submit_button("Generate My Strategy")
        
        if submit:
            if not name or not skills or not desc:
                st.error("Please fill in your name, skills, and description.")
            else:
                data = {
                    "name": name,
                    "skills": [s.strip() for s in skills.split(",")],
                    "experience_level": exp,
                    "goal": goal,
                    "project_category": category,
                    "current_stage": stage,
                    "project_description": desc,
                    "planned_features": [f.strip() for f in features.split(",")],
                    "tech_stack": [t.strip() for t in stack.split(",")],
                    "team_size": team_size
                }
                try:
                    res = httpx.post(f"{BASE_URL}/profile", json=data)
                    if res.status_code == 200:
                        st.success("Profile created! Initializing AI Strategist...")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Backend error. Is the FastAPI server running?")
                except Exception as e:
                    st.error(f"Connection error: {e}")

else:
    # Sync Session State with Backend Profile
    if 'progress' not in st.session_state:
        st.session_state.progress = profile.get('progress', {
            "idea": True if profile['current_stage'] != "Idea" else False, 
            "mvp": False, 
            "deployment": False, 
            "readme": False, 
            "demo_video": False
        })
        
    p = st.session_state.progress

    time_left = st.sidebar.slider("Hours remaining until Demo Day", 1, 120, 96, help="120h = Day 1 (Enable) | 24h = Day 5 (Demo)")
    
    if 'last_time_left' not in st.session_state or st.session_state.last_time_left != time_left:
        st.session_state.last_time_left = time_left
        st.session_state.needs_analysis = True

    days_left = time_left // 24
    hours_left = time_left % 24
    st.sidebar.markdown(f"""
    <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); padding: 15px; border-radius: 10px; text-align: center; color: white; border: 1px solid #334155; margin-bottom: 15px; margin-top: 10px;">
        <span style="color: #94a3b8; font-size: 0.75em; text-transform: uppercase; font-weight: 700; letter-spacing: 1px;">Demo Day Countdown</span>
        <h2 style="color: #38bdf8; margin: 8px 0 4px 0; font-size: 1.6em; font-weight: 800; font-family: monospace;">{days_left:02d}d : {hours_left:02d}h</h2>
        <span style="color: #64748b; font-size: 0.7em;">{time_left} hours remaining</span>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("---")
    st.sidebar.subheader("✅ Progress Tracker")
    changed = False
    new_idea = st.sidebar.checkbox("Idea Solidified", value=p.get('idea', False))
    if new_idea != p.get('idea'): p['idea'] = new_idea; changed = True
    new_mvp = st.sidebar.checkbox("MVP Functional", value=p.get('mvp', False))
    if new_mvp != p.get('mvp'): p['mvp'] = new_mvp; changed = True
    new_dep = st.sidebar.checkbox("App Deployed", value=p.get('deployment', False))
    if new_dep != p.get('deployment'): p['deployment'] = new_dep; changed = True
    new_readme = st.sidebar.checkbox("README Completed", value=p.get('readme', False))
    if new_readme != p.get('readme'): p['readme'] = new_readme; changed = True
    new_video = st.sidebar.checkbox("Demo Video Ready", value=p.get('demo_video', False))
    if new_video != p.get('demo_video'): p['demo_video'] = new_video; changed = True
    
    if changed:
        profile['progress'] = p
        httpx.post(f"{BASE_URL}/profile", json=profile)
        st.session_state.needs_analysis = True
        st.rerun()

    # --- MAIN ENGINE EXECUTION ---
    if st.session_state.get('needs_analysis', True):
        with st.spinner("🤖 AI Strategist analyzing project, scope, and risks..."):
            try:
                # 1. Get Readiness
                res_readiness = httpx.post(f"{BASE_URL}/readiness", json=p)
                readiness_score = res_readiness.json().get('score', 0)
                st.session_state.readiness_data = res_readiness.json()
                
                # 2. Call Strategist Engine
                active_block = st.session_state.get('blocker_analysis')
                active_blocker = ""
                active_blocker_error = ""
                active_blocker_category = ""
                active_blocker_severity = ""
                if active_block:
                    active_blocker = st.session_state.get('dash_blocker_input', '')
                    active_blocker_error = st.session_state.get('dash_error_input', '')
                    active_blocker_category = active_block.get('blocker_category', '')
                    active_blocker_severity = active_block.get('severity', '')

                strat_req = {
                    "profile": profile,
                    "deadline_hours": time_left,
                    "readiness_score": readiness_score,
                    "active_blocker": active_blocker,
                    "active_blocker_error": active_blocker_error,
                    "active_blocker_category": active_blocker_category,
                    "active_blocker_severity": active_blocker_severity
                }
                res_strat = httpx.post(f"{BASE_URL}/strategist", json=strat_req)
                if res_strat.status_code == 200:
                    strat_data = res_strat.json()
                    st.session_state.strat_data = strat_data
                    
                    # 3. Call Team Match with identified missing skills
                    missing_skills = strat_data.get('team_formation_intel_missing_skills', [])
                    match_req = {
                        "profile": profile,
                        "readiness_score": readiness_score,
                        "missing_skills": missing_skills
                    }
                    res_team = httpx.post(f"{BASE_URL}/team-match", json=match_req)
                    if res_team.status_code == 200:
                        st.session_state.team_data = res_team.json()
                    
                    # 4. Contextual Resources
                    res_context = httpx.post(f"{BASE_URL}/contextual-resources", json={
                        "next_action": strat_data['next_best_action']['action'], 
                        "project_category": profile['project_category']
                    })
                    if res_context.status_code == 200:
                        st.session_state.resource_data = res_context.json()
                        
                    # 5. Workshops
                    res_workshops = httpx.post(f"{BASE_URL}/recommend-workshops", json=profile)
                    if res_workshops.status_code == 200:
                        st.session_state.workshop_data = res_workshops.json()
                        
                st.session_state.needs_analysis = False
            except Exception as e:
                st.error(f"Engine failure: {e}")
                st.session_state.needs_analysis = False
        st.rerun()

    # --- DASHBOARD RENDER ---
    
    if 'strat_data' not in st.session_state:
        st.info("Awaiting Strategist Analysis...")
        st.stop()
        
    strat = st.session_state.strat_data
    


    # Define tabs for modern layout
    tab_dashboard, tab_strategy, tab_teams, tab_mentors, tab_alerts, tab_showcase, tab_resources = st.tabs([
        "🧭 Compass Dashboard", 
        "🗺️ Strategy & Scope", 
        "🤝 Co-Founder & Teams", 
        "💡 Mentor Assistance", 
        "🔌 Webhook Alerts", 
        "👥 Venue Showcase & Stats",
        "💎 Sponsor Perks & Workshops"
    ])
    
    # ---------------- TAB 1: DASHBOARD ----------------
    with tab_dashboard:
        # Initialize simulator session state
        if 'sim_active' not in st.session_state:
            st.session_state.sim_active = None

        # Extract baseline values from context
        score = st.session_state.readiness_data.get('score', 0)
        nba = strat.get('next_best_action', {})
        b_strat = strat.get('builder_strategy', {})
        prob = strat.get('probabilities', {})
        fail_intel = strat.get('why_teams_fail')
        sg = strat.get('skill_gap_analysis', {})
        m_intel = strat.get('mentor_intelligence', {})
        
        current_situation = b_strat.get('current_situation', 'MVP build in progress.')
        biggest_risk = b_strat.get('biggest_risk', 'None identified.')
        biggest_opportunity = b_strat.get('biggest_opportunity', 'None identified.')
        
        nba_action = nba.get('action', 'N/A')
        nba_reason = nba.get('reason', 'N/A')
        nba_time = nba.get('estimated_time', 'N/A')
        nba_impact = nba.get('impact', 'N/A')

        # Baseline values
        orig_win_prob = prob.get('winning_probability', 62)
        orig_completion_prob = prob.get('completion_probability', 78)
        orig_readiness = score
        orig_risk = strat.get('strategic_context', {}).get('risk_level', 'HIGH')

        orig_nba_action = nba_action
        orig_nba_reason = nba_reason
        orig_nba_impact = nba_impact
        orig_nba_time = nba_time
        
        blocker_analysis = st.session_state.get('blocker_analysis')
        if blocker_analysis:
            gain_int = blocker_analysis.get('gain_integer', 16)
            orig_nba_win_odds = f"{orig_win_prob}% → {orig_win_prob + gain_int}% (+{gain_int}%)"
        elif not p.get('mvp'):
            orig_nba_win_odds = f"{orig_win_prob}% → {orig_win_prob + 20}% (+20%)"
        elif not p.get('deployment'):
            orig_nba_win_odds = f"{orig_win_prob}% → {orig_win_prob + 16}% (+16%)"
        else:
            orig_nba_win_odds = f"{orig_win_prob}%"

        orig_failure_risks = fail_intel.get('top_failure_risks', []) if fail_intel else []
        orig_skills_current = sg.get('current_strengths', [])
        orig_skills_missing = sg.get('missing_skills', [])

        orig_match_name = "N/A"
        orig_match_comp = "N/A"
        orig_match_gap = "N/A"
        if 'team_data' in st.session_state and st.session_state.team_data.get('matches'):
            first_match = st.session_state.team_data['matches'][0]
            orig_match_name = first_match.get('team_name', 'N/A')
            orig_match_comp = f"{first_match.get('compatibility_score', 92)}%"
            orig_match_gap = first_match.get('gap_filled', 'N/A')
        else:
            orig_match_name = "Frontend Developer"
            orig_match_comp = "92%"
            orig_match_gap = "Frontend Development"

        orig_mentor_type = m_intel.get('recommended_mentor_type', 'DevOps Specialist')
        orig_mentor_why = m_intel.get('why', 'Deployment Risk')

        sim_active = st.session_state.sim_active

        # Simulated States calculation
        if sim_active == "deploy":
            display_win_prob = f"{orig_win_prob}% ➔ {min(95, orig_win_prob + 16)}%"
            display_win_delta = "+16% (Simulated Deploy)"
            display_completion_prob = f"{orig_completion_prob}% ➔ {min(95, orig_completion_prob + 10)}%"
            display_completion_delta = "+10% (Simulated)"
            display_readiness = f"{orig_readiness}% ➔ {min(100, orig_readiness + 16)}%"
            display_readiness_delta = "+16% (Simulated)"
            display_risk = "HIGH ➔ LOW"
            
            display_nba_action = "Simulate Pitch Practice"
            display_nba_reason = "MVP is deployed successfully! The next critical task is preparing your presentation slide deck to wow the judges."
            display_nba_impact = "High"
            display_nba_time = "1 hour"
            display_nba_win_odds = f"{min(95, orig_win_prob + 16)}% ➔ {min(95, orig_win_prob + 23)}%"
            
            display_failure_risks = [
                "~~1. Deployment Missing~~ (RESOLVED)",
                "2. Scope Creep",
                "3. Missing Frontend Skills"
            ]
            
            display_blocker_intel = {
                "blocker": "Vercel Build Failure",
                "root_cause": "Missing Environment Variables",
                "fix_plan": ["1. Open Vercel Project Dashboard", "2. Add database variables to environment settings", "3. Re-trigger build from main branch"],
                "impact": "Winning Odds +16% (SIMULATED RESOLVED)"
            }
            
            display_skill_gap = {
                "current": orig_skills_current,
                "missing": orig_skills_missing
            }
            
            display_team_intel = {
                "name": orig_match_name,
                "comp": orig_match_comp,
                "gap": orig_match_gap
            }
            
            display_mentor_intel = {
                "type": "DevOps Specialist",
                "reason": "Verify build caching and SSL setup (SIMULATED RESOLVED)"
            }

        elif sim_active == "teammate":
            display_win_prob = f"{orig_win_prob}% ➔ {min(95, orig_win_prob + 10)}%"
            display_win_delta = "+10% (Simulated Teammate)"
            display_completion_prob = f"{orig_completion_prob}% ➔ {min(95, orig_completion_prob + 7)}%"
            display_completion_delta = "+7% (Simulated)"
            display_readiness = f"{orig_readiness}% ➔ {min(100, orig_readiness + 5)}%"
            display_readiness_delta = "+5% (Simulated)"
            display_risk = "HIGH ➔ MEDIUM"
            
            display_nba_action = "Onboard Frontend Teammate"
            display_nba_reason = "Now that you matched with a Frontend Developer, grant repository permissions and align on the dashboard design API."
            display_nba_impact = "High"
            display_nba_time = "45 mins"
            display_nba_win_odds = f"{min(95, orig_win_prob + 10)}% ➔ {min(95, orig_win_prob + 16)}%"
            
            display_failure_risks = [
                "1. Deployment Missing",
                "2. Scope Creep",
                "~~3. Missing Frontend Skills~~ (RESOLVED via Matchmaker)"
            ]
            
            display_blocker_intel = {
                "blocker": "Vercel Build Failure",
                "root_cause": "Missing Environment Variables",
                "fix_plan": ["1. Check environment variables", "2. Redeploy"],
                "impact": "Unresolved"
            }
            
            display_skill_gap = {
                "current": list(set(orig_skills_current + ["Frontend Development"])),
                "missing": [s for s in orig_skills_missing if s.lower() != "frontend"]
            }
            
            display_team_intel = {
                "name": "Frontend Developer (Joined!)",
                "comp": "100%",
                "gap": "Frontend Development (Filled)"
            }
            
            display_mentor_intel = {
                "type": "DevOps Specialist",
                "reason": "Need deployment help since the teammate is resolving UI files."
            }

        elif sim_active == "cut":
            display_win_prob = f"{orig_win_prob}% ➔ {min(95, orig_win_prob + 21)}%"
            display_win_delta = "+21% (Simulated Scope Cut)"
            display_completion_prob = f"{orig_completion_prob}% ➔ {min(95, orig_completion_prob + 15)}%"
            display_completion_delta = "+15% (Simulated)"
            display_readiness = f"{orig_readiness}% ➔ {min(100, orig_readiness + 10)}%"
            display_readiness_delta = "+10% (Simulated)"
            display_risk = "HIGH ➔ LOW"
            
            display_nba_action = "Deploy Trimmed MVP"
            display_nba_reason = "With non-essential features (Analytics, Billing) cut, focus on deployment of core code immediately."
            display_nba_impact = "Critical"
            display_nba_time = "20 mins"
            display_nba_win_odds = f"{min(95, orig_win_prob + 21)}% ➔ {min(95, orig_win_prob + 26)}%"
            
            display_failure_risks = [
                "1. Deployment Missing",
                "~~2. Scope Creep~~ (RESOLVED: Non-essential features cut)",
                "3. Missing Frontend Skills"
            ]
            
            display_blocker_intel = {
                "blocker": "Vercel Build Failure",
                "root_cause": "Missing Environment Variables",
                "fix_plan": ["1. Open settings", "2. Redeploy"],
                "impact": "Unresolved"
            }
            
            display_skill_gap = {
                "current": orig_skills_current,
                "missing": orig_skills_missing
            }
            
            display_team_intel = {
                "name": orig_match_name,
                "comp": orig_match_comp,
                "gap": orig_match_gap
            }
            
            display_mentor_intel = {
                "type": "DevOps Specialist",
                "reason": "Deployment is still the main blocker after cutting features."
            }

        else:
            display_win_prob = f"{orig_win_prob}%"
            display_win_delta = None
            display_completion_prob = f"{orig_completion_prob}%"
            display_completion_delta = None
            display_readiness = f"{orig_readiness}%"
            display_readiness_delta = None
            display_risk = orig_risk
            
            display_nba_action = orig_nba_action
            display_nba_reason = orig_nba_reason
            display_nba_impact = orig_nba_impact
            display_nba_time = orig_nba_time
            display_nba_win_odds = orig_nba_win_odds
            
            raw_risks = orig_failure_risks
            display_failure_risks = []
            if len(raw_risks) > 0:
                display_failure_risks.append(f"1. {raw_risks[0]}")
            else:
                display_failure_risks.append("1. Deployment Missing")
                
            if len(raw_risks) > 1:
                display_failure_risks.append(f"2. {raw_risks[1]}")
            else:
                display_failure_risks.append("2. Scope Creep")
                
            if len(raw_risks) > 2:
                display_failure_risks.append(f"3. {raw_risks[2]}")
            else:
                display_failure_risks.append("3. Missing Frontend Skills")
            
            if blocker_analysis:
                display_blocker_intel = {
                    "blocker": st.session_state.dash_blocker_input,
                    "root_cause": blocker_analysis.get('root_cause', 'N/A'),
                    "fix_plan": blocker_analysis.get('fix_plan', [blocker_analysis.get('recommended_action', 'Fix blocker')]),
                    "impact": f"+{blocker_analysis.get('gain_integer', 16)}% Winning Probability"
                }
            else:
                display_blocker_intel = None
                
            display_skill_gap = {
                "current": orig_skills_current if orig_skills_current else ["AI", "Backend"],
                "missing": orig_skills_missing if orig_skills_missing else ["Frontend", "Design"]
            }
            
            display_team_intel = {
                "name": orig_match_name,
                "comp": orig_match_comp,
                "gap": orig_match_gap
            }
            
            display_mentor_intel = {
                "type": orig_mentor_type,
                "reason": orig_mentor_why
            }

        # ---------------- ROW 1: HUGE HERO CARD & SIMULATOR ----------------
        sim_label = f" <span style='background-color: rgba(34, 211, 238, 0.2); color: #22d3ee; padding: 2px 10px; border-radius: 8px; font-size: 0.8em; margin-left: 10px;'>SIMULATION ACTIVE: {sim_active.upper()}</span>" if sim_active else ""
        
        hero_template = textwrap.dedent("""
        <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); padding: 35px; border-radius: 16px; border: 1px solid #1e293b; color: white; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.25); position: relative; overflow: hidden;">
            <div style="position: absolute; right: -20px; top: -20px; font-size: 10rem; color: rgba(34, 211, 238, 0.03); font-weight: 800; pointer-events: none; font-family: sans-serif;">🎯</div>
            <div style="display: flex; align-items: center; margin-bottom: 8px;">
                <span style="color: #22d3ee; font-size: 0.95rem; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 700; display: inline-block;">🎯 NEXT BEST ACTION</span>
                {sim_label}
            </div>
            <h1 style="color: #ffffff; margin-top: 0; font-weight: 800; font-size: 2.6rem; margin-bottom: 12px; letter-spacing: -0.5px;">{nba_action}</h1>
            
            <div style="font-size: 1.2rem; line-height: 1.6; color: #cbd5e1; margin-bottom: 25px; max-width: 850px;">
                <strong>Why?</strong> {nba_reason}
            </div>
            
            <div style="display: flex; gap: 30px; font-size: 1.05rem; background: rgba(15, 23, 42, 0.6); padding: 15px 25px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.05); width: fit-content; flex-wrap: wrap;">
                <div>⏱️ <strong>Est. Time:</strong> <span style="color: #22d3ee; font-weight: 700;">{nba_time}</span></div>
                <div style="border-left: 1px solid #334155; padding-left: 20px;">🔥 <strong>Action Impact:</strong> <span style="color: #10b981; font-weight: 700;">{nba_impact}</span></div>
                <div style="border-left: 1px solid #334155; padding-left: 20px;">📈 <strong>Winning Probability:</strong> <span style="color: #10b981; font-weight: 700;">{display_win_prob}</span></div>
            </div>
        </div>
        """)
        hero_html = hero_template.format(
            sim_label=sim_label,
            nba_action=display_nba_action,
            nba_reason=display_nba_reason,
            nba_time=display_nba_time,
            nba_impact=display_nba_impact,
            display_win_prob=display_win_prob
        )
        render_html(hero_html)
        
        # Interactive Decision Simulator Button Panel
        st.markdown("<div style='font-size: 0.9em; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;'>🎮 JUDGE DECISION SIMULATOR</div>", unsafe_allow_html=True)
        col_s1, col_s2, col_s3, col_s4 = st.columns(4)
        with col_s1:
            if st.button("🚀 Simulate Deploying MVP", use_container_width=True):
                st.session_state.sim_active = "deploy"
                st.rerun()
        with col_s2:
            if st.button("🤝 Simulate Finding Frontend Teammate", use_container_width=True):
                st.session_state.sim_active = "teammate"
                st.rerun()
        with col_s3:
            if st.button("✂️ Simulate Cutting Analytics Feature", use_container_width=True):
                st.session_state.sim_active = "cut"
                st.rerun()
        with col_s4:
            if st.session_state.get('sim_active') is not None:
                if st.button("🔄 Reset Simulator", use_container_width=True):
                    st.session_state.sim_active = None
                    st.rerun()

        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

        # ---------------- ROW 2: 3 EXECUTIVE METRICS ----------------
        st.markdown("<div style='font-size: 0.9em; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;'>📊 EXECUTIVE STATE ASSESSMENT</div>", unsafe_allow_html=True)
        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            st.metric(
                label="Completion Probability",
                value=display_completion_prob,
                delta=display_completion_delta
            )
        with col_m2:
            st.metric(
                label="Submission Readiness",
                value=display_readiness,
                delta=display_readiness_delta
            )
        with col_m3:
            delta_val = None
            if sim_active == "deploy":
                delta_val = "HIGH ➔ LOW"
            elif sim_active == "teammate":
                delta_val = "HIGH ➔ MEDIUM"
            elif sim_active == "cut":
                delta_val = "HIGH ➔ LOW"
            st.metric(
                label="Strategic Risk",
                value=display_risk.split('➔')[-1].strip() if '➔' in display_risk else display_risk,
                delta=delta_val,
                delta_color="normal"
            )

        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

        # ---------------- ROW 3: WHY TEAMS FAIL ----------------
        st.markdown("<div style='font-size: 0.9em; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;'>📉 CRITICAL RISK ENGINE: WHY TEAMS FAIL</div>", unsafe_allow_html=True)
        top_risks_html = "".join([f"<li style='margin-bottom: 8px; font-size: 1.05rem;'>{risk}</li>" for risk in display_failure_risks])
        why_fail_html = textwrap.dedent(f"""
        <div style="background-color: rgba(15, 23, 42, 0.7); border: 1px solid #1e293b; border-radius: 16px; padding: 25px; margin-bottom: 20px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                <span style="color: #ef4444; font-weight: 700; text-transform: uppercase; font-size: 0.9rem; letter-spacing: 1px;">⚠️ Top Failure Threats</span>
                <span style="background-color: rgba(239, 68, 68, 0.1); color: #ef4444; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 0.85rem;">
                    Failure Risk Odds: {100 - (int(display_completion_prob.split('➔')[-1].replace('%','').strip()) if '➔' in display_completion_prob else int(display_completion_prob.replace('%','').strip()))}%
                </span>
            </div>
            <ul style="margin: 0; padding-left: 20px; color: #cbd5e1; line-height: 1.6;">
                {top_risks_html}
            </ul>
            <div style="margin-top: 15px; font-size: 0.9rem; color: #94a3b8; border-top: 1px solid #1e293b; padding-top: 12px;">
                <strong>Strategic Reasoning:</strong> {fail_intel.get('reasoning') if fail_intel else 'High unresolved risk factors are present.'}
            </div>
        </div>
        """)
        render_html(why_fail_html)

        # ---------------- ROW 4: BLOCKER INTELLIGENCE ----------------
        st.markdown("<div style='font-size: 0.9em; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;'>🔌 BLOCKER INTELLIGENCE</div>", unsafe_allow_html=True)
        if display_blocker_intel:
            fix_steps = "".join([f"<li style='margin-bottom: 4px;'>{step}</li>" for step in display_blocker_intel['fix_plan']])
            border_color = "#ef4444" if "SIMULATED RESOLVED" not in display_blocker_intel['impact'] and not sim_active else "#10b981"
            bg_color = "rgba(15, 23, 42, 0.7)"
            badge_color = "#ef4444" if "SIMULATED RESOLVED" not in display_blocker_intel['impact'] and not sim_active else "#10b981"
            badge_bg = "rgba(239, 68, 68, 0.1)" if "SIMULATED RESOLVED" not in display_blocker_intel['impact'] and not sim_active else "rgba(16, 185, 129, 0.1)"
            
            blocker_html = textwrap.dedent(f"""
            <div style="background-color: {bg_color}; border: 1px solid #1e293b; border-left: 6px solid {border_color}; border-radius: 16px; padding: 25px; margin-bottom: 20px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <span style="color: {border_color}; font-weight: 700; text-transform: uppercase; font-size: 0.9rem; letter-spacing: 1px;">🚨 Blocker Diagnostics</span>
                    <span style="background-color: {badge_bg}; color: {badge_color}; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 0.85rem;">
                        Impact: {display_blocker_intel['impact']}
                    </span>
                </div>
                <div style="margin-bottom: 12px; font-size: 1.1rem; color: #f8fafc;">
                    <strong>Current Blocker:</strong> {display_blocker_intel['blocker']}
                </div>
                <div style="background-color: rgba(15, 23, 42, 0.4); padding: 12px; border-radius: 8px; border: 1px solid #1e293b; margin-bottom: 12px; font-size: 0.95rem; color: #cbd5e1;">
                    <strong>🔍 Root Cause:</strong> {display_blocker_intel['root_cause']}
                </div>
                <div style="background-color: rgba(15, 23, 42, 0.4); padding: 12px; border-radius: 8px; border: 1px solid #1e293b; font-size: 0.95rem; color: #cbd5e1;">
                    <strong>👉 Fix Plan:</strong>
                    <ol style="margin: 5px 0 0 20px; padding: 0;">
                        {fix_steps}
                    </ol>
                </div>
            </div>
            """)
            render_html(blocker_html)
        else:
            st.info("No active blockers detected. Expand the Blocker Diagnostics input below to run diagnostics.")

        with st.expander("🛠️ Enter / Diagnose Technical Blocker", expanded=False):
            col_bl1, col_bl2 = st.columns([2, 1])
            with col_bl1:
                blocker_input = st.text_input("Active Blocker:", placeholder="e.g. Vercel deployment failing", key="dash_blocker_input_new")
                error_input = st.text_area("Build error logs (optional):", placeholder="e.g. build error: command not found Vercel", key="dash_error_input_new")
            with col_bl2:
                st.markdown("<div style='height: 25px;'></div>", unsafe_allow_html=True)
                if st.button("🚨 Diagnose Blocker", key="btn_diagnose_blocker", use_container_width=True):
                    if not blocker_input:
                        st.error("Please enter your blocker.")
                    else:
                        with st.spinner("Analyzing blocker severity and probability gains..."):
                            blocker_req = {
                                "profile": profile,
                                "current_blocker": blocker_input,
                                "build_error": error_input,
                                "current_winning_probability": prob.get('winning_probability', 50)
                            }
                            try:
                                res_block = httpx.post(f"{BASE_URL}/analyze-blocker", json=blocker_req, timeout=30.0)
                                if res_block.status_code == 200:
                                    st.session_state.blocker_analysis = res_block.json()
                                    st.session_state.dash_blocker_input = blocker_input
                                    st.session_state.dash_error_input = error_input
                                    st.session_state.needs_analysis = True
                                    st.rerun()
                                else:
                                    st.error("Failed to analyze blocker from backend.")
                            except Exception as ex:
                                st.error(f"Error analyzing blocker: {ex}")
                
                if st.session_state.get('blocker_analysis'):
                    if st.button("🗑️ Clear Active Blocker", key="btn_clear_blocker", use_container_width=True):
                        st.session_state.blocker_analysis = None
                        st.session_state.dash_blocker_input = ""
                        st.session_state.dash_error_input = ""
                        st.session_state.needs_analysis = True
                        st.rerun()

        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

        # ---------------- ROW 5: SKILL GAP ANALYSIS ----------------
        st.markdown("<div style='font-size: 0.9em; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;'>🧩 SKILL GAP ANALYSIS</div>", unsafe_allow_html=True)
        current_skills_html = ", ".join([f"<span style='background-color: rgba(16, 185, 129, 0.1); color: #10b981; padding: 4px 10px; border-radius: 8px; font-weight: 600; font-size: 0.9rem;'>{s}</span>" for s in display_skill_gap['current']])
        missing_skills_html = ", ".join([f"<span style='background-color: rgba(239, 68, 68, 0.1); color: #ef4444; padding: 4px 10px; border-radius: 8px; font-weight: 600; font-size: 0.9rem;'>{s}</span>" for s in display_skill_gap['missing']]) if display_skill_gap['missing'] else "<span style='color: #10b981; font-weight: 600;'>None (Full Team)</span>"
        
        skill_gap_html = textwrap.dedent(f"""
        <div style="background-color: rgba(15, 23, 42, 0.7); border: 1px solid #1e293b; border-radius: 16px; padding: 25px; margin-bottom: 20px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                <div>
                    <h5 style="color: #94a3b8; margin: 0 0 10px 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 1px;">Current Skills</h5>
                    <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                        {current_skills_html}
                    </div>
                </div>
                <div>
                    <h5 style="color: #94a3b8; margin: 0 0 10px 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 1px;">Missing Gaps</h5>
                    <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                        {missing_skills_html}
                    </div>
                </div>
            </div>
            <div style="margin-top: 15px; font-size: 0.9rem; color: #94a3b8; border-top: 1px solid #1e293b; padding-top: 12px;">
                <strong>Expected Team Risk:</strong> {sg.get('team_risk', 'Low')} &bull; {sg.get('expected_impact', 'N/A')}
            </div>
        </div>
        """)
        render_html(skill_gap_html)

        # ---------------- ROW 6: Team Formation Intelligence ----------------
        st.markdown("<div style='font-size: 0.9em; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;'>🤝 TEAM FORMATION INTELLIGENCE</div>", unsafe_allow_html=True)
        team_match_html = textwrap.dedent(f"""
        <div style="background-color: rgba(15, 23, 42, 0.7); border: 1px solid #1e293b; border-radius: 16px; padding: 25px; margin-bottom: 20px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <span style="color: #22d3ee; font-weight: 700; text-transform: uppercase; font-size: 0.9rem; letter-spacing: 1px;">🤝 Recommended Co-Founder Match</span>
                <span style="background-color: rgba(34, 211, 238, 0.1); color: #22d3ee; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 0.85rem;">
                    Compatibility Score: {display_team_intel['comp']}
                </span>
            </div>
            <div style="font-size: 1.15rem; color: #f8fafc; margin-bottom: 8px;">
                <strong>Match Recommendation:</strong> {display_team_intel['name']}
            </div>
            <div style="font-size: 0.95rem; color: #cbd5e1;">
                <strong>Gap Filled:</strong> {display_team_intel['gap']}
            </div>
            <div style="margin-top: 12px; font-size: 0.9rem; color: #94a3b8; border-top: 1px solid #1e293b; padding-top: 12px;">
                <strong>Why this match?</strong> {'Matches missing stack elements to ensure the MVP can be showcased successfully.' if sim_active else (st.session_state.team_data['matches'][0]['reason'] if 'team_data' in st.session_state and st.session_state.team_data.get('matches') else 'Matches needed hackathon stack.')}
            </div>
        </div>
        """)
        render_html(team_match_html)

        # ---------------- ROW 7: MENTOR INTELLIGENCE ----------------
        st.markdown("<div style='font-size: 0.9em; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;'>💡 MENTOR INTELLIGENCE</div>", unsafe_allow_html=True)
        mentor_intel_html = textwrap.dedent(f"""
        <div style="background-color: rgba(15, 23, 42, 0.7); border: 1px solid #1e293b; border-radius: 16px; padding: 25px; margin-bottom: 20px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <span style="color: #22d3ee; font-weight: 700; text-transform: uppercase; font-size: 0.9rem; letter-spacing: 1px;">🧑‍🏫 Recommended Mentor Persona</span>
                <span style="background-color: rgba(34, 211, 238, 0.1); color: #22d3ee; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 0.85rem;">
                    {display_mentor_intel['type']}
                </span>
            </div>
            <div style="font-size: 0.95rem; color: #cbd5e1;">
                <strong>Core Reason:</strong> {display_mentor_intel['reason']}
            </div>
        </div>
        """)
        render_html(mentor_intel_html)

        # Collapsible timelines, showcases, perks and helper panels below
        st.markdown("---")
        st.markdown("### 🔍 Support Features & Details")
        
        # Event Rhythm Timeline calculation
        active_step = 1
        if time_left <= 24:
            active_step = 5
        elif time_left <= 48:
            active_step = 4
        elif time_left <= 72:
            active_step = 3
        elif time_left <= 96:
            active_step = 2
            
        steps = [
            {"num": 1, "label": "Enable (D1)"},
            {"num": 2, "label": "Integrate (D2)"},
            {"num": 3, "label": "Design (D3)"},
            {"num": 4, "label": "Build (D4)"},
            {"num": 5, "label": "Demo (D5)"}
        ]
        
        timeline_html = '<div style="display: flex; align-items: center; justify-content: space-between; width: 100%; margin-bottom: 15px; background-color: rgba(15, 23, 42, 0.7); padding: 20px; border-radius: 16px; border: 1px solid #1e293b; box-shadow: 0 4px 12px rgba(0,0,0,0.1); overflow-x: auto;">'
        for i, step in enumerate(steps):
            is_active = step["num"] == active_step
            is_completed = step["num"] < active_step
            
            if is_active:
                bg_color = "#22d3ee"
                text_color = "#0b1120"
                label_color = "#22d3ee"
                font_weight = "800"
                shadow = "0 0 12px rgba(34, 211, 238, 0.4)"
            elif is_completed:
                bg_color = "rgba(16, 185, 129, 0.2)"
                text_color = "#10b981"
                label_color = "#10b981"
                font_weight = "600"
                shadow = "none"
            else:
                bg_color = "rgba(30, 41, 59, 0.7)"
                text_color = "#64748b"
                label_color = "#64748b"
                font_weight = "500"
                shadow = "none"
                
            timeline_html += f"""
            <div style="display: flex; flex-direction: column; align-items: center; min-width: 90px; z-index: 2;">
                <div style="width: 36px; height: 36px; border-radius: 50%; background-color: {bg_color}; color: {text_color}; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 14px; box-shadow: {shadow}; transition: all 0.3s ease;">
                    {step["num"]}
                </div>
                <div style="margin-top: 8px; font-size: 12px; font-weight: {font_weight}; color: {label_color}; white-space: nowrap;">
                    {step["label"]}
                </div>
            </div>
            """
            
            if i < len(steps) - 1:
                connector_color = "#10b981" if step["num"] < active_step else "#1e293b"
                timeline_html += f'<div style="flex-grow: 1; height: 3px; background-color: {connector_color}; margin: 0 10px; transform: translateY(-14px); min-width: 20px; z-index: 1;"></div>'
                
        timeline_html += '</div>'

        with st.expander("📅 Event Rhythm Timeline Tracker", expanded=False):
            st.markdown(timeline_html, unsafe_allow_html=True)

        with st.expander("🔍 Detailed AI Scopes & Judge Simulation Scorecard", expanded=False):
            col_exp1, col_exp2 = st.columns(2)
            with col_exp1:
                st.markdown("##### 👤 Builder Profile & Summary")
                st.markdown(textwrap.dedent(f"""
                - **Builder:** {profile.get('name', 'Anonymous')} ({profile.get('experience_level', 'Intermediate')})
                - **Category:** {profile.get('project_category', 'Other')}
                - **Tech Stack:** {', '.join(profile.get('tech_stack', []))}
                """).strip())
                
                idea_intel = strat.get('idea_intelligence', {})
                st.markdown("##### 💡 Idea Intelligence")
                st.markdown(textwrap.dedent(f"""
                - **Advantage:** {idea_intel.get('strongest_advantage', 'N/A')}
                - **Failure Risk:** {idea_intel.get('biggest_failure_risk', 'N/A')}
                - **Least Valuable:** {idea_intel.get('least_valuable_feature', 'N/A')}
                """).strip())
                
                scope_intel = strat.get('scope_analysis', {})
                st.markdown("##### ✂️ Scope Reduction Recommendations")
                st.markdown(f"**Recommended Cuts:** {', '.join(scope_intel.get('remove', scope_intel.get('recommended_cuts', []))) or 'None'}")
                st.markdown(f"**Rationale:** {scope_intel.get('reasoning', scope_intel.get('reason', 'N/A'))}")
                
            with col_exp2:
                judge_intel = strat.get('judge_simulation', {})
                st.markdown("##### ⚖️ AI Judge Simulator Scorecard")
                st.markdown(textwrap.dedent(f"""
                - **Problem Relevance:** {judge_intel.get('problem_relevance', 'N/A')}/10
                - **Innovation:** {judge_intel.get('innovation', 'N/A')}/10
                - **Feasibility:** {judge_intel.get('execution_feasibility', 'N/A')}/10
                - **AI Usage:** {judge_intel.get('ai_usage', 'N/A')}/10
                - **Judge Concern:** *{judge_intel.get('likely_concern', 'N/A')}*
                """).strip())
                
                st.markdown("##### 🤝 Recommended Matchmaking & Placements")
                if 'team_data' in st.session_state and st.session_state.team_data.get('matches'):
                    for match in st.session_state.team_data['matches'][:2]:
                        st.markdown(f"- **{match['team_name']}** (Fill: `{match['gap_filled']}`) | 📍 {match['contact']}\n  *{match['reason']}*")
                else:
                    st.markdown("- *No matching teams in pool.*")




    # ---------------- TAB 2: STRATEGY & SCOPE ----------------
    with tab_strategy:
        st.markdown("### 🗺️ Strategy Planner & Judge Simulation")
        
        col_scope, col_strat = st.columns(2)
        with col_scope:
            st.markdown("#### ✂️ Scope Analyzer")
            scope = strat['scope_analysis']
            st.error(f"**Scope Risk:** {scope['scope_risk']}")
            st.markdown("**Recommended Cuts:**")
            for cut in scope['recommended_cuts']:
                st.markdown(f"- ❌ {cut}")
            st.info(f"**Expected Time Saved:** {scope['expected_time_saved']}")
            st.caption(f"**Why:** {scope['reason']}")

        with col_strat:
            st.markdown("#### 🗺️ Builder Strategy")
            b_strat = strat['builder_strategy']
            st.success("**BUILD (High Judging Impact):**")
            for b in b_strat['build']:
                st.markdown(f"- ✅ {b}")
            st.warning("**REMOVE (Low Judging Impact):**")
            for r in b_strat['remove']:
                st.markdown(f"- 🗑️ {r}")
            st.caption(f"**Strategy Rationale:** {b_strat['reason']}")
            
        st.markdown("---")
        
        st.markdown("#### ⚖️ AI Judge Simulator")
        judge = strat['judge_simulation']
        col_j1, col_j2 = st.columns(2)
        with col_j1:
            st.markdown(f"**Problem Relevance:** {judge['problem_relevance']}")
            st.markdown(f"**Innovation:** {judge['innovation']}")
            st.markdown(f"**Execution Feasibility:** {judge['execution_feasibility']}")
            st.markdown(f"**AI Usage:** {judge['ai_usage']}")
        with col_j2:
            st.markdown(f"**Top Strength:** 💎 {judge['top_strength']}")
            st.markdown(f"**Top Weakness:** 🚩 {judge['top_weakness']}")
            st.error(f"**Most Likely Concern:** {judge['likely_concern']}")
            st.success(f"**Judge Recommendation:** {judge['recommendation']}")

    # ---------------- TAB 3: CO-FOUNDER & TEAMS & VENUE MAP ----------------
    with tab_teams:
        st.markdown("### 🤝 Co-Founder Matchmaking & Venue Finder")
        
        col_skill, col_team = st.columns([1, 2])
        
        with col_skill:
            st.markdown("#### 🧩 Skill Gap Analysis")
            sg = strat['skill_gap_analysis']
            st.markdown("**Strengths:**")
            st.markdown(", ".join([f"✓ {s}" for s in sg['current_strengths']]))
            st.markdown("**Missing:**")
            st.markdown(", ".join([f"✗ {s}" for s in sg['missing_skills']]))
            st.warning(f"**Team Risk:** {sg['team_risk']}")
            st.caption(sg['expected_impact'])

        with col_team:
            st.markdown("#### 🤝 Recommended Placements")
            if 'team_data' in st.session_state and st.session_state.team_data.get('matches'):
                for match in st.session_state.team_data['matches']:
                    st.markdown(f"**{match['team_name']}** (Gap Filled: `{match['gap_filled']}`)")
                    st.markdown(f"**Compatibility:** {match['compatibility_score']}% | 📍 Location: {match['contact']}")
                    st.caption(match['reason'])
                    st.markdown("<hr style='margin: 8px 0;'>", unsafe_allow_html=True)
            else:
                st.info("No immediate team matches found.")
                
        st.markdown("---")
        
        # Interactive Venue Map Navigator
        st.markdown("#### 📍 Room & Venue Map Navigator")
        st.caption("Select a matched team to pinpoint their exact layout coordinates in the venue.")
        
        if 'team_data' in st.session_state and st.session_state.team_data.get('matches'):
            matches = st.session_state.team_data['matches']
            match_names = [m['team_name'] for m in matches]
            selected_match_name = st.selectbox("Select matched team to highlight on map:", match_names)
            
            selected_loc = ""
            for m in matches:
                if m['team_name'] == selected_match_name:
                    selected_loc = m['contact']
                    break
                    
            # Identify highlight state
            lounge_b = "highlight" if "Lounge B" in selected_loc else ""
            lounge_a = "highlight" if "Lounge A" in selected_loc else ""
            stage = "highlight" if "Main Stage" in selected_loc else ""
            room_a = "highlight" if "Room A" in selected_loc else ""
            room_b = "highlight" if "Room B" in selected_loc else ""
            room_c = "highlight" if "Room C" in selected_loc else ""
            partner = "highlight" if "Partner Lounge" in selected_loc else ""
            
            st.markdown(textwrap.dedent(f"""
            <div class="venue-map">
                <div class="zone {stage}" style="grid-column: span 4;">🎭 MAIN STAGE {f'({selected_loc})' if stage else ''}</div>
                <div class="zone {partner}">🤝 PARTNER LOUNGE {f'({selected_loc})' if partner else ''}</div>
                <div class="zone {room_a}">🏫 WORKSHOP A {f'({selected_loc})' if room_a else ''}</div>
                <div class="zone {room_b}">🏫 WORKSHOP B {f'({selected_loc})' if room_b else ''}</div>
                <div class="zone {room_c}">🏫 WORKSHOP C {f'({selected_loc})' if room_c else ''}</div>
                <div class="zone {lounge_a}" style="grid-column: span 2;">🛋️ LOUNGE A {f'({selected_loc})' if lounge_a else ''}</div>
                <div class="zone {lounge_b}" style="grid-column: span 2;">🛋️ LOUNGE B {f'({selected_loc})' if lounge_b else ''}</div>
            </div>
            """), unsafe_allow_html=True)
        else:
            st.info("No matching data available to render the map.")

    # ---------------- TAB 4: MENTOR ASSISTANCE ----------------
    with tab_mentors:
        st.markdown("### 💡 Interactive Mentor Support")
        st.markdown("Select a mentor to draft a perfect, context-aware assistance request using AI.")
        
        mentors = [
            {"name": "Jane Doe", "expertise": ["Python", "FastAPI", "AI"], "availability": "10:00 AM - 2:00 PM"},
            {"name": "John Smith", "expertise": ["React", "UI/UX", "Streamlit"], "availability": "2:00 PM - 6:00 PM"}
        ]
        
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.info("👥 **Available Mentors:**\n\n" + "\n\n".join([f"**{m['name']}**\n*Expertise:* {', '.join(m['expertise'])}\n*Available:* {m['availability']}" for m in mentors]))
            
        with col_m2:
            st.markdown("#### 💬 Draft Request")
            selected_m = st.selectbox("Choose Mentor:", [m["name"] for m in mentors])
            blocker_text = st.text_area("Describe your technical blocker/question in detail:", placeholder="e.g. My app crashes when starting uvicorn, it says port 8000 already in use.")
            
            target_mentor = next(m for m in mentors if m["name"] == selected_m)
            
            if st.button("Generate Blocker Help Request"):
                if not blocker_text:
                    st.error("Please enter details about your blocker.")
                else:
                    with st.spinner("🤖 AI Coach composing message..."):
                        req_data = {
                            "profile": profile,
                            "mentor_name": target_mentor["name"],
                            "mentor_expertise": target_mentor["expertise"],
                            "blocker_description": blocker_text
                        }
                        try:
                            res = httpx.post(f"{BASE_URL}/draft-mentor-request", json=req_data, timeout=30.0)
                            if res.status_code == 200:
                                draft_msg = res.json().get("drafted_message", "")
                                st.success("AI request drafted! Copy the text below to Slack/Discord:")
                                st.code(draft_msg, language="text")
                            else:
                                st.error("Failed to generate message from backend.")
                        except Exception as ex:
                            st.error(f"Error drafting request: {ex}")

    # ---------------- TAB 5: WEBHOOK ALERTS ----------------
    with tab_alerts:
        st.markdown("### 🔌 Team Channel Notifications (Discord/Slack)")
        st.markdown("Integrate the copilot with your private Discord/Slack channel. Simulate alerts for high-risk situations or next steps.")
        
        webhook = st.text_input("Enter Discord Webhook URL:", placeholder="https://discord.com/api/webhooks/...")
        
        # Calculate risk details
        risk_res = httpx.post(f"{BASE_URL}/risk", json={
            "remaining_time_hours": time_left,
            "progress": p,
            "readiness_score": score
        })
        risk_lvl = "LOW"
        risk_reason = ""
        if risk_res.status_code == 200:
            risk_lvl = risk_res.json().get("risk_level", "LOW")
            risk_reason = risk_res.json().get("reason", "")
            
        st.markdown("#### 🖼️ Message Preview")
        # Draw a mock discord embed visual block
        embed_color = "#2ecc71" if risk_lvl.upper() == "LOW" else ("#e67e22" if risk_lvl.upper() == "MEDIUM" else "#e74c3c")
        discord_preview_html = textwrap.dedent(f"""
        <div style="background-color: #36393f; border-left: 4px solid {embed_color}; padding: 15px; border-radius: 4px; color: #dcddde; font-family: sans-serif;">
            <div style="font-weight: 700; color: white; margin-bottom: 5px;">🧭 Builder Compass AI - Status Alert</div>
            <div style="font-size: 0.9em; margin-bottom: 10px;">Live update from your team's hackathon project.</div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 10px 0;">
                <div><strong>📊 Readiness:</strong> {score}%</div>
                <div><strong>🚨 Risk Assessment:</strong> {risk_lvl} ({risk_reason})</div>
            </div>
            <div style="margin-top: 10px;"><strong>🎯 Next Best Action:</strong> {nba['action']}</div>
        </div>
        """)
        render_html(discord_preview_html)
        
        if st.button("Dispatch Alert to Discord"):
            if not webhook:
                st.error("Please enter a webhook URL.")
            elif not webhook.startswith("https://"):
                st.error("Webhook must be a valid URL starting with https://")
            else:
                with st.spinner("Pushing payload to Discord..."):
                    payload = {
                        "webhook_url": webhook,
                        "action_title": nba['action'],
                        "action_reason": nba['reason'],
                        "risk_level": risk_lvl,
                        "readiness_score": score
                    }
                    try:
                        res = httpx.post(f"{BASE_URL}/discord-alert", json=payload)
                        if res.status_code == 200:
                            st.success("Successfully dispatched alert! Check your Discord channel.")
                        else:
                            st.error(f"Failed: {res.text}")
                    except Exception as e:
                        st.error(f"Connection error: {e}")

    # ---------------- TAB 6: PERKS & WORKSHOPS ----------------
    with tab_resources:
        st.markdown("### 📚 Sponsor Perks & Workshop Intelligence")
        
        col_res, col_ws = st.columns(2)
        with col_res:
             st.subheader("💎 Context-Aware Sponsor Perks")
             if 'resource_data' in st.session_state and st.session_state.resource_data:
                 for r in st.session_state.resource_data:
                     with st.expander(f"🛠️ {r['name']} ({r['category']})"):
                         st.write(r['description'])
                         if r.get('why_recommended'):
                             st.markdown("**Why Recommended?**")
                             for why in r['why_recommended']:
                                 st.markdown(f"✓ {why}")
                         st.link_button("Claim Perk", r['url'])
             else:
                 st.info("Resources will load shortly.")
                 
        with col_ws:
            st.subheader("📚 Workshop Scheduler Nav")
            if 'workshop_data' in st.session_state:
                recs = st.session_state.workshop_data
                for w in recs['must_attend']: 
                    st.error(f"🔥 MUST ATTEND: {w.get('title', 'TBD')} ({w.get('day', 'TBD')} - {w.get('venue', 'TBD')})")
                for w in recs['recommended']: 
                    st.warning(f"⭐️ RECOMMENDED: {w.get('title', 'TBD')} ({w.get('day', 'TBD')} - {w.get('venue', 'TBD')})")
                for w in recs['skip']:
                    st.info(f"💤 SKIP: {w.get('title', 'TBD')} (Low relevance for stack)")
            else:
                st.info("Workshops are loading...")

    # ---------------- TAB 6: VENUE SHOWCASE & STATS ----------------
    with tab_showcase:
        st.markdown("### 👥 Venue Intelligence & Project Showcase")
        st.markdown("Discover what other teams are building, inspect category saturation, and view skill demands in the venue.")
        
        try:
            res_intel = httpx.get(f"{BASE_URL}/venue-intelligence")
            if res_intel.status_code == 200:
                intel = res_intel.json()
                
                # 1. Headline Metrics
                col_st1, col_st2, col_st3 = st.columns(3)
                with col_st1:
                    st.metric(label="Total Venue Projects", value=intel["total_projects"])
                with col_st2:
                    st.metric(label="Average Readiness Score", value=f"{intel['average_readiness']}%")
                with col_st3:
                    st.metric(label="Active Categories", value=len(intel["category_distribution"]))
                
                st.markdown("---")
                
                # 2. Skill Shortages & Category Saturation
                col_sat, col_skills = st.columns(2)
                
                with col_sat:
                    st.markdown("#### 📊 Category Saturation")
                    st.caption("How many projects are competing in each category?")
                    for cat, count in intel["category_distribution"].items():
                        # Simple custom progress bar indicator
                        pct = int((count / intel["total_projects"]) * 100)
                        st.markdown(f"**{cat}** ({count} projects)")
                        st.progress(pct / 100.0)
                        
                with col_skills:
                    st.markdown("#### 🔥 Top Skill Demands")
                    st.caption("Which technical skills are in highest demand by empty team slots?")
                    for skill_demand in intel["most_demanded_skills"]:
                        st.success(f"**{skill_demand['skill']}**: Needed by **{skill_demand['count']}** teams")
                
                st.markdown("---")
                
                # 3. Project Showcase Grid
                st.markdown("#### 📂 Project Showcase")
                st.caption("Expand any team card to review their concept, stack, and table location.")
                
                for team in intel["project_showcase"]:
                    status_emoji = "🚀" if team["current_readiness"] >= 60 else ("🛠️" if team["current_readiness"] >= 30 else "💡")
                    with st.expander(f"{status_emoji} {team['team_name']} | Readiness: {team['current_readiness']}% | {team['category']}"):
                        st.markdown(f"**Description:** {team['description']}")
                        st.markdown(f"**Missing Skills Needed:** {', '.join(team['needed_skills']) if team['needed_skills'] else 'None (Full Team)'}")
                        st.markdown(f"📍 **Location:** {team['venue_location']}")
            else:
                st.error("Failed to load venue statistics from backend.")
        except Exception as e:
            st.error(f"Could not connect to venue intelligence: {e}")

    # --- Upgraded Global Floating Action Chatbot ---
    with st.container():
        # Styled pill-shaped floating copilot button labeled "AI Command Center"
        with st.popover("AI Command Center", key="copilot_popover", use_container_width=False):
            # Custom Header with Glowing Orb & Subtitle
            col_hdr_left, col_hdr_right = st.columns([8, 1])
            with col_hdr_left:
                st.markdown("<div class='copilot-header'><span class='copilot-orb-wrapper'><span class='copilot-orb'></span></span><strong>AI Command Center</strong></div>", unsafe_allow_html=True)
                st.markdown("<div class='copilot-subtitle'>Strategic Hackathon Advisor</div>", unsafe_allow_html=True)
            with col_hdr_right:
                st.markdown("<div class='copilot-close'>×</div>", unsafe_allow_html=True)
            
            st.markdown("<div class='copilot-divider'></div>", unsafe_allow_html=True)

            # Initialize local session state chat history
            if "chatbot_history" not in st.session_state:
                st.session_state.chatbot_history = [
                    {"role": "assistant", "content": "Hi! I am your strategic hackathon copilot. Ask me about your next action, scope adjustments, blockers, or pitching!"}
                ]

            # Trigger logic for quick buttons
            clicked_query = None
            bot_reply = None

            # Welcome State Action Grid (only shown if there are no custom user queries yet)
            user_messages = [m for m in st.session_state.chatbot_history if m["role"] == "user"]
            if not user_messages:
                st.markdown("<div class='welcome-title'>What would you like help with?</div>", unsafe_allow_html=True)
                
                col_c1, col_c2 = st.columns(2)
                with col_c1:
                    q_analyze = st.button("🔍 Analyze Project", key="chat_q_analyze_btn", use_container_width=True)
                    q_risks = st.button("⚠️ Find Risks", key="chat_q_risks_btn", use_container_width=True)
                    q_readiness = st.button("🚀 Improve Readiness", key="chat_q_readiness_btn", use_container_width=True)
                    q_resources = st.button("📦 Recommend Resources", key="chat_q_resources_btn", use_container_width=True)
                with col_c2:
                    q_nba = st.button("🧠 Next Best Action", key="chat_q_nba_btn", use_container_width=True)
                    q_audit = st.button("🎯 Audit Submission", key="chat_q_audit_btn", use_container_width=True)
                    q_mentors = st.button("🤝 Find Mentors", key="chat_q_mentors_btn", use_container_width=True)
                    q_scope = st.button("📈 Optimize Scope", key="chat_q_scope_btn", use_container_width=True)
            else:
                # Provide a quick way to return to the welcome menu
                if st.button("Clear Chat / Show Actions", key="clear_chat_history_btn", use_container_width=True):
                    st.session_state.chatbot_history = [
                        {"role": "assistant", "content": "Hi! I am your strategic hackathon copilot. Ask me about your next action, scope adjustments, blockers, or pitching!"}
                    ]
                    st.rerun()
                
                # Zero out triggers if welcome state is bypassed
                q_analyze = q_risks = q_readiness = q_resources = q_nba = q_audit = q_mentors = q_scope = False

            # Diagnostic triggers execution
            if q_analyze:
                clicked_query = "Analyze Project"
                sg_data = strat.get('skill_gap_analysis', {})
                idea_intel = strat.get('idea_intelligence', {})
                bot_reply = f"""<div class='copilot-card card-info'>
  <div class='card-header'>📊 Project Analysis</div>
  <div class='card-title'>{idea_intel.get('project_type', 'Software')} Category</div>
  <div class='card-body'>
    • <strong>Complexity:</strong> {idea_intel.get('complexity', 'Medium')}<br/>
    • <strong>Strengths:</strong> {', '.join(sg_data.get('current_strengths', [])) if sg_data.get('current_strengths') else 'None listed'}<br/>
    • <strong>Skill Gaps:</strong> {', '.join(sg_data.get('missing_skills', [])) if sg_data.get('missing_skills') else 'None identified'}<br/>
    • <strong>Core Advantage:</strong> {idea_intel.get('strongest_advantage', 'N/A')}<br/>
    • <strong>High-Value Feature:</strong> {idea_intel.get('most_valuable_feature', 'N/A')}<br/>
    • <strong>Prunable Feature:</strong> {idea_intel.get('least_valuable_feature', 'N/A')}
  </div>
</div>"""

            elif q_risks:
                clicked_query = "Find Risks"
                active_blocker = strat.get('strategic_context', {}).get('active_blocker', '') if isinstance(strat.get('strategic_context'), dict) else (strat.get('active_blocker') if hasattr(strat, 'active_blocker') else '')
                risk_level = strat.get('strategic_context', {}).get('risk_level', 'HIGH')
                card_class = 'card-critical' if risk_level == 'HIGH' else ('card-warning' if risk_level == 'MEDIUM' else 'card-success')
                
                blocker_snippet = ""
                if active_blocker:
                    blocker_snippet = f"<br/>• 🚨 <strong>Active Blocker:</strong> {active_blocker} (Severity: {strat.get('strategic_context', {}).get('active_blocker_severity', 'Critical')})"
                    
                risks_list = ""
                if fail_intel and fail_intel.get('top_failure_risks'):
                    risks_list = "<br/>• <strong>Vulnerability Factors:</strong><br/>" + "<br/>".join([f"  - {r}" for r in fail_intel['top_failure_risks']])
                    
                bot_reply = f"""<div class='copilot-card {card_class}'>
  <div class='card-header'>⚠️ Risk Assessment</div>
  <div class='card-title'>Risk Level: {risk_level}</div>
  <div class='card-body'>
    • <strong>Failure Probability:</strong> {fail_intel.get('probability_of_failure', 50) if fail_intel else 50}%<br/>
    • <strong>Reasoning:</strong> {fail_intel.get('reasoning', 'Project in planning or build phase.') if fail_intel else 'N/A'}{blocker_snippet}{risks_list}
  </div>
</div>"""

            elif q_readiness:
                clicked_query = "Improve Readiness"
                blocker_analysis = st.session_state.get('blocker_analysis')
                recs_desc = ""
                if blocker_analysis:
                    recs_desc = f"• <strong>Action Required:</strong> Resolve active blocker '<em>{blocker_analysis.get('recommended_action', 'Fix blocker')}</em>' to regain <strong>+{blocker_analysis.get('gain_integer', 16)}%</strong> winning probability.<br/>"
                
                bot_reply = f"""<div class='copilot-card card-success'>
  <div class='card-header'>🚀 Readiness Optimizer</div>
  <div class='card-title'>Current Score: {score}%</div>
  <div class='card-body'>
    {recs_desc}
    • <strong>Best Improvement Opportunity:</strong> {prob.get('best_improvement', 'N/A')}<br/>
    • <strong>Projected Odds Gain:</strong> {prob.get('expected_new_score', 'N/A')}<br/>
    • <strong>Checked Milestones:</strong> Idea ({'✓' if p.get('idea') else '✗'}), MVP ({'✓' if p.get('mvp') else '✗'}), Deployed ({'✓' if p.get('deployment') else '✗'}), README ({'✓' if p.get('readme') else '✗'}), Video ({'✓' if p.get('demo_video') else '✗'})
  </div>
</div>"""

            elif q_resources:
                clicked_query = "Recommend Resources"
                resources_snippet = ""
                if 'resource_data' in st.session_state and st.session_state.resource_data:
                    for r in st.session_state.resource_data[:2]:
                         resources_snippet += f"• 💎 <strong>{r['name']}</strong> ({r['category']}): {r['description']} <a href='{r['url']}' target='_blank'>Claim Perk →</a><br/>"
                else:
                    resources_snippet = "• No sponsor perks loaded.<br/>"
                    
                workshops_snippet = ""
                if 'workshop_data' in st.session_state and st.session_state.workshop_data:
                    w_recs = st.session_state.workshop_data
                    for w in w_recs.get('must_attend', []):
                         workshops_snippet += f"• 🔥 <strong>Must Attend:</strong> {w.get('title', 'TBD')} ({w.get('day', 'TBD')} @ {w.get('venue', 'TBD')})<br/>"
                    for w in w_recs.get('recommended', []):
                         workshops_snippet += f"• ⭐️ <strong>Recommended:</strong> {w.get('title', 'TBD')} ({w.get('day', 'TBD')} @ {w.get('venue', 'TBD')})<br/>"
                else:
                    workshops_snippet = "• No workshops scheduled.<br/>"
                    
                bot_reply = f"""<div class='copilot-card card-info'>
  <div class='card-header'>📦 Resources & Workshop Guide</div>
  <div class='card-title'>Recommended sponsor perks & events</div>
  <div class='card-body'>
    <strong>Sponsor Perks:</strong><br/>
    {resources_snippet}
    <br/>
    <strong>Workshops:</strong><br/>
    {workshops_snippet}
  </div>
</div>"""

            elif q_nba:
                clicked_query = "Next Best Action"
                bot_reply = f"""<div class='copilot-card card-success'>
  <div class='card-header'>🧠 Next Best Action</div>
  <div class='card-title'>{display_nba_action}</div>
  <div class='card-body'>
    • <strong>Why:</strong> {display_nba_reason}<br/>
    • <strong>Estimated Time:</strong> {display_nba_time}<br/>
    • <strong>Completion Impact:</strong> {display_nba_impact}<br/>
    • <strong>Skipped Risk:</strong> {strat.get('next_best_action', {}).get('if_skipped', 'Readiness remains stalled.')}
  </div>
</div>"""

            elif q_audit:
                clicked_query = "Audit Submission"
                judge_intel = strat.get('judge_simulation', {})
                risk_details = ""
                if fail_intel and fail_intel.get('top_failure_risks'):
                    risk_details = "<br/>• <strong>Vulnerability Risks:</strong><br/>" + "<br/>".join([f"  - {r}" for r in fail_intel['top_failure_risks']])
                
                bot_reply = f"""<div class='copilot-card card-warning'>
  <div class='card-header'>🎯 Pitch & Submission Audit</div>
  <div class='card-title'>Mock Scorecard Diagnostics</div>
  <div class='card-body'>
    • <strong>Problem Relevance:</strong> {judge_intel.get('problem_relevance', '7/10')}<br/>
    • <strong>Innovation Index:</strong> {judge_intel.get('innovation', '7/10')}<br/>
    • <strong>Feasibility Score:</strong> {judge_intel.get('execution_feasibility', '8/10')}<br/>
    • <strong>Likely Panel Concern:</strong> {judge_intel.get('likely_concern', 'N/A')}<br/>
    • <strong>Strategist Pivot:</strong> {judge_intel.get('recommendation', 'Prioritize shipping a functional build over slides.')}
    {risk_details}
  </div>
</div>"""

            elif q_mentors:
                clicked_query = "Find Mentors"
                mentor_intel = strat.get('mentor_intelligence', {})
                bot_reply = f"""<div class='copilot-card card-info'>
  <div class='card-header'>🤝 Mentor Placement Recommendation</div>
  <div class='card-title'>Recommended Specialty: {mentor_intel.get('recommended_mentor_type', 'General Dev Mentor')}</div>
  <div class='card-body'>
    • <strong>Strategic Need:</strong> {mentor_intel.get('why', 'To assist with build phase and general strategy.')}<br/>
    • <strong>Target Expertise:</strong> {', '.join(mentor_intel.get('expertise', [])) if mentor_intel.get('expertise') else 'General hackathon prep'}
  </div>
</div>"""

            elif q_scope:
                clicked_query = "Optimize Scope"
                scope_data = strat.get('scope_analysis', {})
                cuts_snippet = "<br/>".join([f"  - ❌ {r}" for r in scope_data.get('remove', scope_data.get('recommended_cuts', []))])
                if not cuts_snippet:
                    cuts_snippet = "  - No recommended cuts! Scope looks clean."
                
                bot_reply = f"""<div class='copilot-card card-warning'>
  <div class='card-header'>📈 Scope Optimization</div>
  <div class='card-title'>Scope Risk: {scope_data.get('scope_risk', 'MEDIUM')}</div>
  <div class='card-body'>
    <strong>Recommended Cuts:</strong><br/>
    {cuts_snippet}<br/>
    <br/>
    <strong>Core Deliverables to Keep:</strong><br/>
    {', '.join(scope_data.get('keep', [])) if scope_data.get('keep') else 'MVP core logic'}<br/>
    <br/>
    • <strong>Reasoning:</strong> {scope_data.get('reasoning', scope_data.get('reason', 'N/A'))}<br/>
    • <strong>Estimated Time Saved:</strong> {scope_data.get('time_saved', 'N/A')}
  </div>
</div>"""

            if clicked_query and bot_reply:
                st.session_state.chatbot_history.append({"role": "user", "content": clicked_query})
                st.session_state.chatbot_history.append({"role": "assistant", "content": bot_reply})
                st.rerun()

            # Render message logs (enabled HTML card renders)
            for msg in st.session_state.chatbot_history:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"], unsafe_allow_html=True)

            # User input inside popover body (no sticky bottom bar!)
            # We use st.text_input inside a form so that it submits cleanly on Enter or button click
            with st.form(key="copilot_chat_form", clear_on_submit=True):
                col_inp, col_sub = st.columns([5, 1.2])
                with col_inp:
                    user_msg = st.text_input(
                        label="Command Input",
                        placeholder="Ask about blockers, deployment, scope...",
                        label_visibility="collapsed",
                        key="global_chatbot_text_input"
                    )
                with col_sub:
                    submit_clicked = st.form_submit_button("Send", use_container_width=True)

            if submit_clicked and user_msg:
                st.session_state.chatbot_history.append({"role": "user", "content": user_msg})

                # Fetch context-aware response from FastAPI backend
                with st.spinner("Analyzing context..."):
                    try:
                        score_val = st.session_state.readiness_data.get('score', 0) if 'readiness_data' in st.session_state else 0
                        chat_payload = {
                            "message": user_msg,
                            "chat_history": st.session_state.chatbot_history[:-1],
                            "profile": profile,
                            "readiness_score": score_val,
                            "insights": strat
                        }
                        chat_res = httpx.post(f"{BASE_URL}/chat", json=chat_payload, timeout=30.0)
                        if chat_res.status_code == 200:
                            bot_reply = chat_res.json().get("response", "I'm having trouble analyzing the strategist context.")
                        else:
                            bot_reply = f"Backend returned error: {chat_res.text}"
                    except Exception as e:
                        bot_reply = f"Could not connect to strategic adviser: {e}"

                st.session_state.chatbot_history.append({"role": "assistant", "content": bot_reply})
                st.rerun()