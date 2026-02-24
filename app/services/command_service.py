from app.services.llm_service import call_llm

SYSTEM = "あなたは営業コーチです。具体的・行動レベルで回答する。"

async def run_command(command_type: str, context: dict) -> str:
    if command_type == "ask":
        prompt = f"質問：{context.get('question', '')}\nコンテキスト：{context}"
    elif command_type == "report":
        prompt = f"以下のデータから上司報告文（Slack形式）を生成せよ。結論→現状→次アクション→相談の順で。\n{context}"
    elif command_type == "plan":
        prompt = f"以下のデータをもとに明日の具体的行動計画（Top3+時間帯）を立案せよ。\n{context}"
    else:
        return "未知のコマンドです"

    return await call_llm([
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": prompt}
    ])
