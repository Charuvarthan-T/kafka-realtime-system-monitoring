from fastapi import FastAPI
from db import database
import services

app = FastAPI(title="Real-Time Observability API")

@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()


@app.get("/metrics/latest")
async def get_latest():
    """
    Returns the most recent system metric entry.
    """
    return await services.get_latest_metric()

@app.get("/metrics/range")
async def get_range(minutes: int = 5):
    """
    Returns system metrics for last N minutes.
    """
    return await services.get_metric_range(minutes)