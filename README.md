# 🧭 Builder Compass AI
Deploy Running : https://launchpath-ai.streamlit.app/

**Tagline:** "AI Project Manager for Hackathon Teams"

Builder Compass AI is a production-ready hackathon copilot designed to help builders avoid common pitfalls, discover relevant resources, and maximize their submission success. It acts as a Staff Engineer in your pocket, telling you exactly what to do next.

## 🚀 Features

- **Builder Onboarding:** Personalized profile creation based on skills and goals.
- **Workshop Intelligence:** Gemini-powered categorization of hackathon workshops.
- **Resource Discovery:** Curated list of sponsor perks and technical resources.
- **Progress Tracking:** Real-time checklist for hackathon deliverables.
- **Readiness Score:** Weighted calculation of how ready you are to submit.
- **Risk Detector:** AI-driven analysis of time vs. tasks to flag high-risk situations.
- **Next Best Action:** **(Hero Feature)** A decision engine that recommends the single highest-impact task to tackle right now.

## 🛠 Architecture

- **Frontend:** Streamlit (Python)
- **Backend:** FastAPI (Python)
- **AI Layer:** Google Gemini API (gemini-2.0-flash)
- **Data Layer:** JSON File-based storage (for rapid MVP deployment)

## 📦 Project Structure

```text
builder-compass-ai/
├── frontend/
│   └── app.py           # Streamlit application
├── backend/
│   ├── main.py          # FastAPI entry point
│   ├── api/             # API routes
│   ├── services/        # Business logic & Gemini integration
│   ├── models/          # Pydantic schemas
│   ├── data/            # JSON data stores
│   └── prompts/         # AI Prompt templates
├── tests/               # Pytest suite
└── Dockerfile           # Containerization
```

## 🚦 Local Setup

### Prerequisites
- Python 3.9+
- Google Gemini API Key (Get it from [AI Studio](https://aistudio.google.com/))

### Steps
1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd builder-compass-ai
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   Create a `.env` file in the root:
   ```text
   GEMINI_API_KEY=your_key_here
   ```

4. **Run the Backend:**
   ```bash
   uvicorn backend.main:app --reload
   ```

5. **Run the Frontend:**
   ```bash
   streamlit run frontend/app.py
   ```

## 🧪 Running Tests
```bash
pytest tests/
```

## 🚢 Deployment

### Backend (Render / Railway)
1. Push to GitHub.
2. Connect to Render as a Web Service.
3. Use `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`.

### Frontend (Streamlit Community Cloud)
1. Push to GitHub.
2. Connect to Streamlit Cloud.
3. Set `BASE_URL` in `app.py` to your backend URL.

## 🔮 Future Vision (Roadmap)
While Builder Compass AI is highly effective for the 5-day buildathon, the future vision extends its capabilities:
- **Devpost Integration:** Auto-fill builder profiles by pasting a Devpost link.
- **Live Venue Mapping:** Integrate Google Maps API to calculate walking time between workshops and main stages.
- **Discord & Slack Webhooks:** Push the "Next Best Action" alerts and coach advice directly to a team's private channel.
- **Real-Time Mentor Matching:** Contextually connect teams with available mentors based on their exact current blocker.
