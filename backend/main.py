from fastapi import FastAPI
from backend.db import database
from backend import services
from backend.anomaly.detectors import detect_anomaly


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


# for anomaly detection

from backend.anomaly.detectors import detect_anomaly

@app.get("/anomalies/cpu")
async def cpu_anomaly(minutes: int = 10):
    rows = await services.get_metric_range(minutes)
    values = [row["cpu_overall"] for row in rows]
    result = detect_anomaly(values)
    result["latest_value"] = values[-1] if values else None
    return result


@app.get("/anomalies/memory")
async def memory_anomaly(minutes: int = 10):
    rows = await services.get_metric_range(minutes)
    values = [row["memory"]["percent"] for row in rows]

    if not values:
        return {"error": "No data"}

    result = detect_anomaly(values)
    result["metric"] = "memory_percent"
    result["latest_value"] = values[-1]
    return result


@app.get("/anomalies/network")
async def network_anomaly(minutes: int = 10):
    rows = await services.get_metric_range(minutes)
    values = [row["network"]["bytes_recv_per_sec"] for row in rows]

    if not values:
        return {"error": "No data"}

    result = detect_anomaly(values)
    result["metric"] = "network_inbound"
    result["latest_value"] = values[-1]
    return result


@app.get("/anomalies/disk")
async def disk_anomaly(minutes: int = 10):
    rows = await services.get_metric_range(minutes)
    values = [row["disk"]["percent"] for row in rows]

    if not values:
        return {"error": "No data"}

    result = detect_anomaly(values)
    result["metric"] = "disk_percent"
    result["latest_value"] = values[-1]
    return result


@app.get("/anomalies/latest")
async def latest_anomalies(minutes: int = 10):
    rows = await services.get_metric_range(minutes)
    if not rows:
        return {"error": "No data"}

    cpu_vals = [row["cpu_overall"] for row in rows]
    mem_vals = [row["memory"]["percent"] for row in rows]
    net_vals = [row["network"]["bytes_recv_per_sec"] for row in rows]
    disk_vals = [row["disk"]["percent"] for row in rows]

    return {
        "cpu": detect_anomaly(cpu_vals),
        "memory": detect_anomaly(mem_vals),
        "network": detect_anomaly(net_vals),
        "disk": detect_anomaly(disk_vals),
        "timestamp": rows[-1]["ts"]
    }
