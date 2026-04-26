# 🔬 Research Paper Summarizer + Insight Agent

An Agentic AI full-stack system that autonomously:
- Fetches and summarizes research papers
- Identifies research gaps
- Generates key insights and novel hypotheses

---

## 📁 Project Structure

```
research_agent/
├── main.py           # FastAPI backend  (POST /analyze)
├── agent_client.py   # Colab agent API caller
├── ui.py             # Streamlit frontend
├── requirements.txt  # All dependencies
└── README.md         # This file
```

---

## ⚙️ Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure the Agent URL
Open `agent_client.py` and replace the placeholder with your real ngrok URL:
```python
AGENT_API_URL = "https://your-ngrok-url/analyze"
```

---

## 🚀 Running the Project

### Terminal 1 — Start FastAPI backend
```bash
uvicorn main:app --reload --port 8000
```
API docs available at: http://localhost:8000/docs

### Terminal 2 — Start Streamlit frontend
```bash
streamlit run ui.py
```
Frontend available at: http://localhost:8501

---

## 🔌 Expected Agent Response Format

Your Colab agent must return JSON in this shape:
```json
{
  "summaries": ["Paper 1: ...", "Paper 2: ..."],
  "insights":  ["Most papers focus on ...", "A common trend is ..."],
  "gaps":      ["No study combines X + Y", "Real-time deployment is ignored"],
  "ideas":     ["Try lightweight models for mobile...", "Combine dataset A with method B..."]
}
```

---

## 🧪 Testing the Backend (without Colab)

You can test the FastAPI endpoint directly using curl or the Swagger UI:

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"topic": "AI in healthcare"}'
```

Or visit: **http://localhost:8000/docs**

---

## ⚠️ Error Handling

| Situation | Handled? |
|-----------|----------|
| Colab agent offline | ✅ ConnectionError caught |
| Agent takes too long | ✅ 120s timeout |
| Bad JSON from agent | ✅ ValueError caught |
| HTTP 4xx/5xx from agent | ✅ HTTPError caught |
| Empty topic input | ✅ Pydantic validation + UI warning |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI + Pydantic |
| Agent Caller | requests |
| AI Logic | External Colab Agent (via ngrok) |
