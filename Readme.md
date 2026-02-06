# AI Operations Assistant

Multi-agent AI system with Planner, Executor, Verifier architecture.

## Features
- LLM reasoning (Google Gemini)
- Real APIs (Weather + Search)
- Multi-agent workflow
- Streamlit UI
- FastAPI backend

## Run locally

### Install
pip install -r requirements.txt

### Start backend
uvicorn main:app --reload

### Start UI
streamlit run app.py
