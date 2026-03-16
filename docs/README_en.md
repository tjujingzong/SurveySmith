# SurveySmith

[中文](../README.md)

SurveySmith is an automated survey/report generation system for researchers. It covers the full pipeline of retrieval, reading & extraction, analysis, writing, and report synthesis with multi-agent collaboration and workflow orchestration.

## Overview
- Convert natural language requests into search queries and retrieve papers
- Read papers in parallel and extract structured information
- Cluster and analyze results to generate trends and insights
- Draft and compile a structured report automatically

## Tech Stack
**Backend**
- Python 3.12+
- AutoGen (multi-agent)
- LangGraph (workflow orchestration)
- FastAPI + Uvicorn
- ChromaDB (vector DB)
- arXiv API

**Frontend**
- Vue 3
- Vite

## Quick Start
1. Install dependencies (backend)
```bash
poetry install
```

2. Configure environment variables
```bash
cp .env.example .env
```
Fill in API keys and adjust `src/core/models.yaml` if needed.

3. Start backend
```bash
poetry run python main.py
```

4. Start frontend
```bash
cd web
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

