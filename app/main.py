from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import init_db
from app.routes import days, commands

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(lifespan=lifespan)
app.include_router(days.router)
app.include_router(commands.router)
