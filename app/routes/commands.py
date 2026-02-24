from fastapi import APIRouter
from app.models import CommandRequest
from app.services.command_service import run_command

router = APIRouter()

@router.post("/commands/run")
async def command_run(body: CommandRequest):
    output = await run_command(body.command_type, body.context)
    return {"output": output}
