LATEST_METRIC_QUERY = """
SELECT 
    ts,
    cpu_overall,
    cpu_per_core,
    memory,
    disk,
    network
FROM system_metrics
ORDER BY ts DESC
LIMIT 1;
"""

RANGE_QUERY = """
SELECT
    ts,
    cpu_overall,
    cpu_per_core,
    memory,
    disk,
    network
FROM system_metrics
WHERE ts >= NOW() - INTERVAL :minutes || ' minutes'
ORDER BY ts ASC;
"""
