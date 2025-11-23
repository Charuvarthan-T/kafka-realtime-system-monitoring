from backend.db import database
from backend.queries import LATEST_METRIC_QUERY, RANGE_QUERY
import json


def parse_row(row):
    """
    Convert JSON strings from DB to real Python objects.
    """
    if row is None:
        return None

    row = dict(row)

    # Fix JSON fields
    row["cpu_per_core"] = json.loads(row["cpu_per_core"])
    row["memory"] = json.loads(row["memory"])
    row["disk"] = json.loads(row["disk"])
    row["network"] = json.loads(row["network"])

    return row


async def get_latest_metric():
    row = await database.fetch_one(LATEST_METRIC_QUERY)
    return parse_row(row)


async def get_metric_range(minutes: int):
    rows = await database.fetch_all(RANGE_QUERY, {"minutes": minutes})
    return [parse_row(r) for r in rows]
