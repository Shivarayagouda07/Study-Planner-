
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv
from google import genai
import json
import os
import re

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Study Planner API", version="1.0.0")

# ─── Gemini Configuration ─────────────────────────────────

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None

MODEL_NAME = "gemini-3.5-flash-lite"


def get_ai_response(prompt: str) -> str:
    """Generate a response using Google Gemini."""

    if client is None:
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is missing. Configure it in Render Environment Variables."
        )

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            raise HTTPException(
                status_code=500,
                detail="Gemini returned an empty response."
            )

        return response.text.strip()

    except HTTPException:
        raise

    except Exception as e:
        print("Gemini API error:", str(e))
        raise HTTPException(
            status_code=502,
            detail="AI service error. Please try again later."
        )


def extract_json(raw: str):
    """Extract JSON from Gemini response."""

    raw = raw.strip()

    # Remove Markdown code fences
    raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\s*```$", "", raw)

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Try extracting the first JSON object
        match = re.search(r"\{.*\}", raw, re.DOTALL)

        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        raise HTTPException(
            status_code=500,
            detail="AI returned malformed JSON. Please try again."
        )


# ─── CORS Configuration ───────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Models ───────────────────────────────────────────────

class Subject(BaseModel):
    name: str
    difficulty: int
    urgency: int
    hours_needed: float
    deadline: Optional[str] = None


class ScheduleRequest(BaseModel):
    subjects: List[Subject]
    available_hours_per_day: float
    study_days: int


class ChatMessage(BaseModel):
    message: str
    history: Optional[List[dict]] = []


class MissedTask(BaseModel):
    subject: str
    planned_hours: float
    completed_hours: float
    date: str


class RecommendationRequest(BaseModel):
    missed_tasks: List[MissedTask]
    upcoming_subjects: List[Subject]


# ─── Health Check ─────────────────────────────────────────

@app.get("/")
def root():
    return {
        "status": "AI Study Planner API is running 🚀",
        "ai_provider": "Google Gemini"
    }


# ─── 1. Auto-Generate Study Schedule ──────────────────────

@app.post("/api/schedule")
async def generate_schedule(req: ScheduleRequest):

    subjects_info = "\n".join([
        f"- {s.name}: difficulty={s.difficulty}/5, "
        f"urgency={s.urgency}/5, "
        f"hours needed={s.hours_needed}h, "
        f"deadline={s.deadline or 'none'}"
        for s in req.subjects
    ])

    prompt = f"""You are an expert academic study planner AI.

A student has the following subjects to study:

{subjects_info}

Available study time: {req.available_hours_per_day} hours/day
Number of study days: {req.study_days}

Generate an optimized day-by-day study schedule.

Rules:
1. Prioritize subjects using difficulty × urgency.
2. Do not exceed available study hours per day.
3. Distribute study sessions sensibly.
4. Cover all subjects.
5. Consider deadlines.
6. Give a practical focus tip for each session.

Return ONLY a valid JSON object in this exact format:

{{
  "priority_scores": [
    {{
      "subject": "...",
      "score": 0.0,
      "reason": "..."
    }}
  ],
  "schedule": [
    {{
      "day": 1,
      "date_label": "Day 1",
      "sessions": [
        {{
          "subject": "...",
          "hours": 0.0,
          "focus_tip": "..."
        }}
      ],
      "total_hours": 0.0
    }}
  ],
  "summary": "..."
}}

Do not include Markdown or explanations outside the JSON.
"""

    raw = get_ai_response(prompt)

    return extract_json(raw)


# ─── 2. Chat Study Assistant ──────────────────────────────

@app.post("/api/chat")
async def chat_assistant(req: ChatMessage):

    system_prompt = """You are a friendly and motivating AI study assistant
for university students.

You help with:
- Study strategies
- Time management
- Subject explanations
- Stress management
- Exam preparation
- Productivity
- Learning techniques

Keep responses concise (under 150 words), warm and actionable.

Use bullet points when listing steps.
Avoid generic advice. Give specific and practical suggestions.
"""

    history_text = ""

    if req.history:
        for item in req.history[-10:]:
            role = item.get("role", "user")
            content = item.get("content", "")

            if role in ["user", "assistant"] and isinstance(content, str):
                history_text += f"\n{role}: {content}"

    prompt = f"""{system_prompt}

Previous conversation:
{history_text}

Current student message:
{req.message}

Respond helpfully to the student.
"""

    reply = get_ai_response(prompt)

    return {
        "reply": reply,
        "role": "assistant"
    }


# ─── 3. Smart Recommendations for Missed Tasks ────────────

@app.post("/api/recommendations")
async def get_recommendations(req: RecommendationRequest):

    missed_info = "\n".join([
        f"- {t.subject}: planned {t.planned_hours}h "
        f"but completed only {t.completed_hours}h on {t.date}"
        for t in req.missed_tasks
    ])

    upcoming_info = "\n".join([
        f"- {s.name}: difficulty={s.difficulty}/5, "
        f"urgency={s.urgency}/5, "
        f"deadline={s.deadline or 'none'}"
        for s in req.upcoming_subjects
    ])

    prompt = f"""You are an intelligent academic study planner.

A student has missed some study sessions:

{missed_info}

Upcoming subjects:

{upcoming_info}

Provide adaptive recommendations to recover from missed tasks
while keeping upcoming subjects on track.

Rules:
1. Avoid overloading the student's schedule.
2. Prioritize urgent and difficult subjects.
3. Suggest realistic recovery hours.
4. Consider upcoming deadlines.
5. Give motivational but practical advice.

Return ONLY valid JSON in this exact format:

{{
  "recovery_plan": [
    {{
      "subject": "...",
      "action": "...",
      "extra_hours": 0.0,
      "priority": "high/medium/low"
    }}
  ],
  "motivational_message": "...",
  "weekly_adjustment": "...",
  "risk_subjects": ["..."]
}}

Do not include Markdown or explanations outside the JSON.
"""

    raw = get_ai_response(prompt)

    return extract_json(raw)
