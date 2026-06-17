# 🤖 AI Research Agent — Self-Correcting Multi-Agent Pipeline   --- https://ai-research-agent-mzby.onrender.com/

A production-grade agentic AI system with a **Planner → Researcher → Critic → Writer** pipeline
and an automatic self-correction loop. Built entirely with **free tools** — no paid cloud required.

## Architecture

```
User Input → Planner → Researcher → Critic
                                      │
                         score≥0.75? ─┤─→ Writer → PDF Report
                                      │
                         score<0.75? ─┘─→ Researcher (retry, up to N times)
```

The **Critic Agent** is the key feature: it scores research quality (0.0–1.0) and
automatically sends substandard research back to the Researcher with specific feedback.

## Free Stack (vs. Azure original)

| Feature | Azure (paid) | This project (free) |
|---|---|---|
| LLM | Azure OpenAI GPT-4 | **Groq + Llama-3.3-70B** |
| Vector Search | Azure AI Search | **ChromaDB + MiniLM** |
| Storage | Azure Blob Storage | **Local filesystem** |
| Deployment | Azure App Service | **Render.com / Railway** |
| Memory/State | Redis | **In-memory + SQLite** |
| Orchestration | LangGraph | **LangGraph** (same!) |

## Setup

### 1. Get a free Groq API key
→ https://console.groq.com (generous free tier, very fast)

### 2. Optional: Tavily web search (free tier)
→ https://tavily.com (enables live web search, 1000 searches/month free)

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

### 5a. CLI usage
```bash
# Basic run
python run.py "research and analyze EV market trends"

# With PDF export
python run.py "analyze the impact of AI on healthcare" --pdf

# More retry iterations
python run.py "quantum computing industry overview" --iterations 5
```

### 5b. Web UI
```bash
python main.py
# Open http://localhost:8000
```

## Project Structure

```
ai-research-agent/
├── agents/
│   ├── state.py        # Shared state schema (LangGraph TypedDict)
│   ├── planner.py      # Breaks task into subtasks
│   ├── researcher.py   # Gathers data per subtask
│   ├── critic.py       # Quality scoring + self-correction decision
│   └── writer.py       # Compiles final structured report
├── utils/
│   ├── llm.py          # Groq LLM wrapper
│   ├── vector_store.py # ChromaDB — task memory & semantic search
│   └── pdf_export.py   # ReportLab PDF generation
├── ui/
│   └── index.html      # Real-time agent thinking UI (SSE streaming)
├── graph.py            # LangGraph pipeline wiring
├── main.py             # FastAPI server
├── run.py              # CLI runner
└── requirements.txt
```

## Key Features

- **Self-correction loop** — Critic scores quality; retries if below 0.75
- **Task memory** — ChromaDB stores past research; agent learns from previous sessions
- **Real-time UI** — SSE streams agent thoughts as they happen
- **PDF export** — Professional report output via ReportLab
- **Modular agents** — Each agent is a separate file; swap models easily

## Deployment (free)

### Render.com
1. Push to GitHub
2. Create new Web Service on Render
3. Build command: `pip install -r requirements.txt`
4. Start command: `python main.py`
5. Add env var `GROQ_API_KEY`

### Railway
```bash
railway login
railway init
railway up
```

## Resume Bullet

> Architected a self-correcting multi-agent research system using **LangGraph** and **Groq (Llama-3.3-70B)** with a Planner–Researcher–Critic–Writer pipeline; implemented quality-gated self-correction loop reducing output vagueness by iterative critic feedback, integrated **ChromaDB** vector search for semantic memory across sessions, and deployed on Render with a streaming SSE frontend.

## License

MIT
