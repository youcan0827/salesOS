from pydantic import BaseModel
from typing import Any

class SaveRequest(BaseModel):
    goals: list[str] = []
    log_text: str = ""
    blockers: list[dict] = []
    tasks: list[dict] = []
    task_memos: list[dict] = []
    metrics: dict[str, Any] = {}
    deals: list[str] = []

class ReflectRequest(BaseModel):
    date: str

class CommandRequest(BaseModel):
    command_type: str  # "ask" | "report" | "plan"
    context: dict[str, Any] = {}

class ImprovementItem(BaseModel):
    issue: str
    cause: str
    action_tomorrow: str

class AiOutput(BaseModel):
    summary: str
    wins: list[str]
    improvements: list[ImprovementItem]
    tomorrow_top3: list[str]
    manager_report_slack: str
    manager_report_email: str
