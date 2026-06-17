"""
FastAPI Backend v2 — AI Research Agent
All new endpoints: docx, pptx, markdown, share, followup, sessions, comparison mode
"""
import asyncio, json, os, uuid
from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from graph import run_agent
from utils.pdf_export import export_pdf
from utils.docx_export import export_docx
from utils.pptx_export import export_pptx
from utils.session_history import save_session, list_sessions, get_session, delete_session
from agents.followup import answer_followup
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="AI Research Agent v2")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

jobs: dict = {}
shared_links: dict = {}


class ResearchRequest(BaseModel):
    task: str
    max_iterations: int = 3
    compare_task: str | None = None


class FollowupRequest(BaseModel):
    question: str


def _run_job(job_id, task, max_iterations):
    try:
        state = run_agent(task, max_iterations)
        jobs[job_id].update({"status": "complete", "result": state})
        jobs[job_id]["thoughts"].extend(state.get("agent_thoughts", []))
        save_session(state)
    except Exception as e:
        jobs[job_id].update({"status": "error", "error": str(e)})


@app.post("/api/research/start")
async def start_research(req: ResearchRequest, bg: BackgroundTasks):
    job_id = str(uuid.uuid4())
    jobs[job_id] = {"status": "running", "thoughts": [], "result": None}
    bg.add_task(_run_job, job_id, req.task, req.max_iterations)
    if req.compare_task:
        cid = str(uuid.uuid4())
        jobs[cid] = {"status": "running", "thoughts": [], "result": None}
        bg.add_task(_run_job, cid, req.compare_task, req.max_iterations)
        jobs[job_id]["compare_job_id"] = cid
    return {"job_id": job_id}


@app.get("/api/research/{job_id}/stream")
async def stream_job(job_id: str):
    async def gen():
        sent = 0
        while True:
            job = jobs.get(job_id)
            if not job:
                yield f"data: {json.dumps({'error': 'not found'})}\n\n"; break
            while sent < len(job.get("thoughts", [])):
                yield f"data: {json.dumps({'thought': job['thoughts'][sent]})}\n\n"; sent += 1
            if job["status"] in ("complete", "error"):
                p = {"status": job["status"]}
                if job["status"] == "complete":
                    r = job["result"]
                    p.update({k: r.get(k) for k in ["final_report","critic_score","iteration",
                        "subtasks","fact_check_stats","fact_check_issues","followup_questions","session_id"]})
                    p["compare_job_id"] = job.get("compare_job_id")
                else:
                    p["error"] = job.get("error")
                yield f"data: {json.dumps(p)}\n\n"; break
            await asyncio.sleep(0.5)
    return StreamingResponse(gen(), media_type="text/event-stream")


def _r(job_id):
    j = jobs.get(job_id)
    return j["result"] if j and j["status"] == "complete" else None


@app.post("/api/research/{job_id}/export-pdf")
async def ep_pdf(job_id: str):
    r = _r(job_id)
    if not r: return {"error": "not complete"}
    p = export_pdf(r["task"], r["final_report"], r["critic_score"], r["iteration"])
    return FileResponse(p, media_type="application/pdf", filename=os.path.basename(p))


@app.post("/api/research/{job_id}/export-docx")
async def ep_docx(job_id: str):
    r = _r(job_id)
    if not r: return {"error": "not complete"}
    p = export_docx(r["task"], r["final_report"], r["critic_score"], r["iteration"], r.get("fact_check_stats", {}))
    return FileResponse(p, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", filename=os.path.basename(p))


@app.post("/api/research/{job_id}/export-pptx")
async def ep_pptx(job_id: str):
    r = _r(job_id)
    if not r: return {"error": "not complete"}
    p = export_pptx(r["task"], r["final_report"], r["critic_score"], r["iteration"], r.get("fact_check_stats", {}))
    return FileResponse(p, media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation", filename=os.path.basename(p))


@app.get("/api/research/{job_id}/markdown")
async def ep_md(job_id: str):
    r = _r(job_id)
    if not r: return PlainTextResponse("not complete")
    return PlainTextResponse(r["final_report"], media_type="text/markdown",
        headers={"Content-Disposition": "attachment; filename=report.md"})


@app.post("/api/research/{job_id}/share")
async def ep_share(job_id: str):
    if job_id not in jobs: return {"error": "not found"}
    token = str(uuid.uuid4())[:8]
    shared_links[token] = job_id
    return {"token": token, "url": f"/shared/{token}"}


@app.get("/api/shared/{token}")
async def ep_get_shared(token: str):
    jid = shared_links.get(token)
    if not jid: return {"error": "Link not found"}
    r = _r(jid)
    if not r: return {"error": "Not ready"}
    return {"task": r["task"], "final_report": r["final_report"], "critic_score": r["critic_score"]}


@app.post("/api/research/{job_id}/followup")
async def ep_followup(job_id: str, req: FollowupRequest):
    r = _r(job_id)
    if not r: return {"error": "not complete"}
    ans = answer_followup(r["task"], r["final_report"], req.question)
    return {"question": req.question, "answer": ans}


@app.get("/api/sessions")
async def ep_sessions():
    return list_sessions()


@app.get("/api/sessions/{sid}")
async def ep_get_session(sid: str):
    s = get_session(sid)
    return s or {"error": "not found"}


@app.delete("/api/sessions/{sid}")
async def ep_del_session(sid: str):
    delete_session(sid); return {"deleted": sid}


ui_dir = os.path.join(os.path.dirname(__file__), "ui")
app.mount("/", StaticFiles(directory=ui_dir, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=os.getenv("APP_HOST","0.0.0.0"),
                port=int(os.getenv("APP_PORT",8000)), reload=True)
