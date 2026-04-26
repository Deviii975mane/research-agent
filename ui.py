import streamlit as st
import requests

# ── CONFIG ────────────────────────────────────────────────
API_URL = "http://127.0.0.1:8000/analyze"

st.set_page_config(page_title="Research Insight Agent", layout="wide")

# ── TITLE ─────────────────────────────────────────────────
st.title("🧠 Research Insight Agent")
st.write("Analyze research PDFs and generate summaries, insights, and answers.")

# ── INPUT SECTION ─────────────────────────────────────────
st.subheader("🔍 Input")

# PDF paths (IMPORTANT)
links_input = st.text_area("Enter PDF file paths (one per line)")

links = [l.strip() for l in links_input.split("\n") if l.strip()]

# Task selection (MATCH BACKEND)
task = st.selectbox(
    "Choose task:",
    ["full", "summary", "insights", "questions"]
)

# Question (only used if task = questions)
question = st.text_input("Ask a question (only for Q&A)")

# ── BUTTON ────────────────────────────────────────────────
if st.button("🚀 Analyze"):

    if not links:
        st.warning("Please enter at least one PDF file path.")
    else:
        payload = {
            "topic": "",          # not used but required
            "links": links,       # ✅ correct key
            "task": task,         # ✅ correct key
            "question": question  # ✅ required for Q&A
        }

        try:
            with st.spinner("Processing... ⏳"):
                response = requests.post(API_URL, json=payload)

            if response.status_code == 200:
                data = response.json()

                st.success("Analysis complete!")

                if data.get("summaries"):
                    st.subheader("📄 Summaries")
                    for s in data["summaries"]:
                        st.write(f"- {s}")

                if data.get("insights"):
                    st.subheader("🔍 Insights")
                    for i in data["insights"]:
                        st.write(f"- {i}")

                if data.get("gaps"):
                    st.subheader("⚠️ Research Gaps")
                    for g in data["gaps"]:
                        st.write(f"- {g}")

                if data.get("ideas"):
                    st.subheader("💡 Ideas / Answers")
                    for idea in data["ideas"]:
                        st.write(f"- {idea}")

            else:
                st.error(f"API Error: {response.text}")

        except Exception as e:
            st.error(f"Error connecting to backend: {e}")