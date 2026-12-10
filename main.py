from fastapi import FastAPI
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import app.models
from app.core.db import Base, engine
from app.api.tasks import router as tasks_router

@asynccontextmanager
async def lifspan(app: FastAPI) -> AsyncGenerator[None, None]:
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()


app = FastAPI(
    title="Task Managment API",
    version="1.0.0",
    lifespan=lifspan,
)

app.include_router(tasks_router)

@app.get("/health", tags=["System"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/test", tags=["Test"])
def test() :
    return {"test": "test is ok"}