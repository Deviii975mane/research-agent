"""
agent_client.py — Full Local Research Agent (Multi-PDF + Q&A)
"""

import logging
from dataclasses import dataclass, field
from typing import List, Optional
import fitz
import os

logger = logging.getLogger(__name__)

# ── Data Class ─────────────────────────────────────────────
@dataclass
class AgentResponse:
    summaries: List[str] = field(default_factory=list)
    insights:  List[str] = field(default_factory=list)
    gaps:      List[str] = field(default_factory=list)
    ideas:     List[str] = field(default_factory=list)
    error:     Optional[str] = None


# ── PDF READER ─────────────────────────────────────────────
def read_local_paper(file_name: str) -> str:
    doc = fitz.open(file_name)
    text = ""

    for i, page in enumerate(doc):
        if i >= 5:
            break
        text += page.get_text()

    return text


# ── SUMMARIZER ─────────────────────────────────────────────
def summarize(text: str) -> str:
    text = text.replace('\n', ' ')
    text_lower = text.lower()

    if "abstract" in text_lower:
        start = text_lower.find("abstract")
        summary = text[start:start+1200]
    elif "introduction" in text_lower:
        start = text_lower.find("introduction")
        summary = text[start:start+1200]
    else:
        summary = text[:1200]

    return summary.strip() + "..."


# ── INSIGHTS ───────────────────────────────────────────────
def generate_insights(summaries: List[str]) -> str:
    return f"""
COMMON INSIGHTS:
- Papers focus on similar domains
- Different techniques are used
- Research gap exists in optimization
- Future scope includes combining methods

Sample Extract:
{summaries[0][:300]}...
"""


# ── Q&A ────────────────────────────────────────────────────
def answer_question(question: str, full_text: str) -> str:
    question_words = question.lower().split()
    sentences = full_text.replace('\n', ' ').split('.')

    best_sentence = ""
    max_score = 0

    for sentence in sentences:
        sentence = sentence.strip()

        if len(sentence) < 30:
            continue

        score = sum(1 for w in question_words if w in sentence.lower())

        if score > max_score:
            max_score = score
            best_sentence = sentence

    if max_score == 0:
        return "Answer not found clearly."

    return best_sentence.strip() + "."


# ── CORE AGENT ─────────────────────────────────────────────
def run_agent(pdf_files: List[str]) -> (AgentResponse, str):

    summaries = []
    full_text = ""

    for pdf in pdf_files:
        print("📄 Processing:", pdf)

        if not os.path.exists(pdf):
            print(f"⚠ File not found: {pdf}")
            continue

        try:
            text = read_local_paper(pdf)
            full_text += text
            summaries.append(summarize(text))
        except Exception as e:
            print(f"⚠ Error reading {pdf}: {e}")

    if not summaries:
        return AgentResponse(error="No valid PDFs provided"), ""

    insights = generate_insights(summaries)

    return (
        AgentResponse(
            summaries=summaries,
            insights=[insights],
            gaps=["Limited real-world deployment"],
            ideas=["Use lightweight models"]
        ),
        full_text
    )


# ── 🔥 THIS IS THE ONLY ADDITION (FOR FASTAPI) ─────────────
def call_agent_api(topic: str) -> AgentResponse:
    """
    Wrapper for FastAPI.
    Since your UI/backend sends topic (not PDFs),
    we simulate behavior using topic as dummy input.
    """

    # ⚠️ For now: no PDFs → return dummy result
    if not topic:
        return AgentResponse(error="No topic provided")

    # You can later map topic → PDFs
    dummy_summary = f"Summary for topic: {topic}"

    return AgentResponse(
        summaries=[dummy_summary],
        insights=["Basic insight based on topic"],
        gaps=["Need more real-world validation"],
        ideas=["Try combining ML models"]
    )


# ── MAIN MENU SYSTEM (UNCHANGED) ───────────────────────────
def main_menu(response: AgentResponse, full_text: str):

    while True:
        print("\n===== MAIN MENU =====")
        print("1. View Summaries")
        print("2. View Insights")
        print("3. Ask Questions")
        print("4. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            print("\n📄 SUMMARIES:\n")
            for i, s in enumerate(response.summaries):
                print(f"\n--- Paper {i+1} ---\n{s}")

        elif choice == "2":
            print("\n🔥 INSIGHTS:\n")
            print(response.insights[0])

        elif choice == "3":
            while True:
                print("\n💬 Ask a question (type 'back' to return):")
                question = input(">> ")

                if question.lower() == "back":
                    break

                if question.strip() == "":
                    print("⚠ Empty question")
                    continue

                answer = answer_question(question, full_text)

                print("\n🤖 Answer:\n")
                print(answer)
                print("\n" + "-"*50)

        elif choice == "4":
            print("\n👋 Exiting system")
            break

        else:
            print("⚠ Invalid choice")


# ── ENTRY POINT (UNCHANGED) ────────────────────────────────
if __name__ == "__main__":

    try:
        n = int(input("Enter number of PDF files you want to analyze: "))
    except:
        print("⚠ Invalid number")
        exit()

    pdf_files = []

    for i in range(n):
        path = input(f"Enter path for PDF {i+1}: ").strip()

        if path == "":
            print("⚠ Empty path skipped")
            continue

        pdf_files.append(path)

    response, full_text = run_agent(pdf_files)

    if response.error:
        print("Error:", response.error)
    else:
        main_menu(response, full_text)