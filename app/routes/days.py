import json
from datetime import date as Date
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from app.templates_setup import templates
from app.database import get_day, upsert_day, update_ai_output, list_days
from app.models import SaveRequest, ReflectRequest
from app.services.reflection_service import run_reflection
from app.services.export_service import export_day

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    today = str(Date.today())
    day = await get_day(today) or {}
    work = json.loads(day.get("work_json") or "{}")
    review = json.loads(day.get("review_json") or "{}")
    ai_output = json.loads(day.get("ai_output_json") or "{}")
    return templates.TemplateResponse("dashboard.html", {
        "request": request, "today": today, "work": work, "review": review, "ai_output": ai_output
    })

@router.get("/days", response_class=HTMLResponse)
async def history(request: Request):
    days = await list_days()
    return templates.TemplateResponse("history.html", {"request": request, "days": days})

@router.get("/days/{date}", response_class=HTMLResponse)
async def day_detail(request: Request, date: str):
    day = await get_day(date) or {}
    work = json.loads(day.get("work_json") or "{}")
    review = json.loads(day.get("review_json") or "{}")
    ai_output = json.loads(day.get("ai_output_json") or "{}")
    return templates.TemplateResponse("dashboard.html", {
        "request": request, "today": date, "work": work, "review": review, "ai_output": ai_output
    })

@router.post("/days/{date}/save", response_class=HTMLResponse)
async def save_day(request: Request, date: str, body: SaveRequest):
    work_json = json.dumps({
        "goals": [{"id": f"g{i+1}", "text": g} for i, g in enumerate(body.goals) if g],
        "tasks": body.tasks,
        "task_memos": body.task_memos,
        "build_pages": []
    }, ensure_ascii=False)
    review_json = json.dumps({
        "activity_log": [{"id": f"l{i+1}", "text": t} for i, t in enumerate(body.log_text.split('\n')) if t],
        "blockers": body.blockers,
        "metrics": body.metrics,
        "deals": [{"id": f"d{i+1}", "text": d} for i, d in enumerate(body.deals) if d],
        "notes_md": ""
    }, ensure_ascii=False)
    await upsert_day(date, work_json, review_json)
    return HTMLResponse('<p class="text-green-600 font-bold">保存しました ✓</p>')

@router.post("/days/{date}/reflect", response_class=HTMLResponse)
async def reflect(request: Request, date: str, body: ReflectRequest):
    day = await get_day(date)
    ai = await run_reflection(day)
    ai_dict = ai.model_dump()
    await update_ai_output(date, json.dumps(ai_dict, ensure_ascii=False))
    work = json.loads(day.get("work_json") or "{}")
    review = json.loads(day.get("review_json") or "{}")
    export_day(date, work, review, ai_dict)
    return templates.TemplateResponse("partials/reflect_result.html", {"request": request, "ai": ai_dict})
