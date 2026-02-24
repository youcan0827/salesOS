import json
from app.models import AiOutput
from app.services.llm_service import call_llm

def build_reflection_prompt(day: dict) -> list:
    work = json.loads(day.get("work_json") or "{}")
    review = json.loads(day.get("review_json") or "{}")

    goals = [g.get("text", "") for g in work.get("goals", [])]
    tasks = work.get("tasks", [])
    activity_log = [l.get("text", "") for l in review.get("activity_log", [])]
    blockers = review.get("blockers", [])
    metrics = review.get("metrics", {})
    deals = [d.get("text", "") for d in review.get("deals", [])]
    custom = metrics.get("custom", [])

    content = f"""営業の日次記録を分析し、JSON形式で内省を返せ。

【今日の目標】
{chr(10).join(f'- {g}' for g in goals)}

【活動ログ】
{chr(10).join(f'- {l}' for l in activity_log)}

【詰まったこと】
{chr(10).join(f'- {b.get("problem","")}（原因：{b.get("cause","")}）' for b in blockers)}

【メトリクス】
focus_minutes:{metrics.get('focus_minutes',0)} completed_tasks:{metrics.get('completed_tasks',0)}
{chr(10).join(f'{c["key"]}:{c["value"]}' for c in custom)}

【タスク】
{chr(10).join(f'- [{t.get("status","todo")}] {t.get("title","")}' for t in tasks)}

【案件メモ】
{chr(10).join(f'- {d}' for d in deals)}

以下のJSON形式で返せ（抽象禁止・行動レベル・報告は結論→現状→次アクション→相談）:
{{
  "summary": "今日の要約（1文）",
  "wins": ["良かった点1", "良かった点2", "良かった点3"],
  "improvements": [
    {{"issue": "課題", "cause": "原因", "action_tomorrow": "明日の具体策"}}
  ],
  "tomorrow_top3": ["明日やること1", "明日やること2", "明日やること3"],
  "manager_report_slack": "Slack形式の上司報告文",
  "manager_report_email": "Email形式の上司報告文"
}}"""

    return [
        {"role": "system", "content": "あなたは営業コーチです。具体的・行動レベルでフィードバックする。"},
        {"role": "user", "content": content}
    ]

async def run_reflection(day: dict) -> AiOutput:
    messages = build_reflection_prompt(day)
    raw = await call_llm(messages)
    start = raw.find("{")
    end = raw.rfind("}") + 1
    data = json.loads(raw[start:end])
    return AiOutput(**data)
