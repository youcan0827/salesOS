import os
import json
from pathlib import Path

EXPORT_DIR = os.getenv("SALESOS_EXPORT_DIR", "~/.salesos/records")

def export_day(date: str, work: dict, review: dict, ai_output: dict):
    base = Path(EXPORT_DIR).expanduser() / date
    base.mkdir(parents=True, exist_ok=True)

    goals = [g.get("text", "") for g in work.get("goals", [])]
    tasks = work.get("tasks", [])
    task_memos = work.get("task_memos", [])
    activity_log = [l.get("text", "") for l in review.get("activity_log", [])]
    blockers = review.get("blockers", [])
    metrics = review.get("metrics", {})
    deals = [d.get("text", "") for d in review.get("deals", [])]

    def memo_details(m, idx):
        p = m.get("premise", {})
        w = m.get("work", {})
        steps = m.get("steps", [])
        d = m.get("deadline", {})
        return f"""<details>
  <summary><strong>タスクメモ{idx}：{m.get("title","")}</strong></summary>

  <details>
    <summary><strong>前提</strong></summary>
    - 背景：{p.get("background","")}
    - 目的：{p.get("purpose","")}
    - 関係者：{p.get("stakeholders","")}
    - 制約：{p.get("constraints","")}
  </details>

  <details>
    <summary><strong>業務</strong></summary>
    - 作業内容：{w.get("what","")}
    - 成果物：{w.get("deliverable","")}
    - 完了条件：{w.get("done_definition","")}
  </details>

  <details>
    <summary><strong>ステップ</strong></summary>
    {chr(10).join(f'    {i+1}. {s}' for i, s in enumerate(steps) if s)}
  </details>

  <details>
    <summary><strong>納期</strong></summary>
    - 期限：{d.get("due_date","")}
    - 中間期限：{d.get("mid_date","")}
    - バッファ：{d.get("buffer_note","")}
  </details>
</details>"""

    md = f"""# {date} WorkOS

---

# 🧠 仕事中（Work Mode）

## 今日の目標
{chr(10).join(f'- {g}' for g in goals)}

## 今日のタスク
{chr(10).join(f'- [{"x" if t.get("status") == "done" else " "}] {t.get("title","")}' for t in tasks)}

## タスクメモ
{chr(10).join(memo_details(m, i+1) for i, m in enumerate(task_memos))}

---

# 🌙 仕事後（Review Mode）

## 活動ログ
{chr(10).join(f'- {l}' for l in activity_log)}

## 詰まったこと
{chr(10).join(f'- 詰まり：{b.get("problem","")}\n  - 原因：{b.get("cause","")}\n  - 次回：{b.get("next_action","")}' for b in blockers)}

## 数値メトリクス
- focus_minutes: {metrics.get('focus_minutes', 0)}
- completed_tasks: {metrics.get('completed_tasks', 0)}
- custom:
{chr(10).join(f'  - {c["key"]}: {c["value"]}' for c in metrics.get('custom', []))}

## 案件メモ
{chr(10).join(f'- {d}' for d in deals)}

---

# 🤖 AI内省

## 今日の要約
{ai_output.get('summary', '')}

## 良かった点
{chr(10).join(f'- {w}' for w in ai_output.get('wins', []))}

## 改善点（原因＋明日の具体策）
{chr(10).join(f'- 課題：{i.get("issue","")}\n  - 原因：{i.get("cause","")}\n  - 明日の具体策：{i.get("action_tomorrow","")}' for i in ai_output.get('improvements', []))}

## 明日のTop3
{chr(10).join(f'- {t}' for t in ai_output.get('tomorrow_top3', []))}

## 上司報告（Slack）
{ai_output.get('manager_report_slack', '')}

## 上司報告（Email）
{ai_output.get('manager_report_email', '')}
"""
    (base / "report.md").write_text(md, encoding="utf-8")
    (base / "data.json").write_text(
        json.dumps({"work": work, "review": review, "ai_output": ai_output}, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
