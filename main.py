"""
main.py — FastAPI Backend for Research Insight Agent (Local Version)
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List
import logging

# 🔥 Import your actual functions
from agent_client import run_agent, answer_question, AgentResponse

# ── Logging ───────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── App ───────────────────────────────────────────────────
app = FastAPI(title="Research Insight Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Request Schema ─────────────────────────────────────────
class AnalyzeRequest(BaseModel):
    topic: str = Field("", description="Research topic")
    links: List[str] = Field(default_factory=list, description="PDF file paths")
    task: str = Field("summary", description="summary | insights | questions")
    question: str = Field("", description="User question")


# ── Response Schema ────────────────────────────────────────
class AnalyzeResponse(BaseModel):
    summaries: List[str]
    insights: List[str]
    gaps: List[str]
    ideas: List[str]


# ── Health Check ───────────────────────────────────────────
@app.get("/")
def health():
    return {"status": "ok"}


# ── Main API ───────────────────────────────────────────────
@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest):

    try:
        logger.info(f"Request: {request}")

        # ❗ Step 1: Run your existing agent
        result, full_text = run_agent(request.links)

        if result.error:
            raise HTTPException(status_code=500, detail=result.error)

        # ❗ Step 2: Handle tasks

        # 🔹 SUMMARY ONLY
        if request.task == "summary":
            return AnalyzeResponse(
                summaries=result.summaries,
                insights=[],
                gaps=[],
                ideas=[]
            )

        # 🔹 INSIGHTS ONLY
        elif request.task == "insights":
            return AnalyzeResponse(
                summaries=[],
                insights=result.insights,
                gaps=result.gaps,
                ideas=result.ideas
            )

        # 🔹 QUESTIONS (Q&A)
        elif request.task == "questions":

            if not request.question:
                raise HTTPException(
                    status_code=400,
                    detail="Question is required for Q&A task"
                )

            answer = answer_question(request.question, full_text)

            return AnalyzeResponse(
                summaries=[],
                insights=[],
                gaps=[],
                ideas=[answer]   # sending answer here
            )

        # 🔹 FULL (default)
        else:
            return AnalyzeResponse(
                summaries=result.summaries,
                insights=result.insights,
                gaps=result.gaps,
                ideas=result.ideas
            )

    except Exception as e:
        logger.exception("Error in /analyze")
        raise HTTPException(status_code=500, detail=str(e))