#!/usr/bin/env python3

import json
import time
import logging
from kafka import KafkaConsumer
import psycopg2
from psycopg2.extras import Json
from datetime import datetime, timezone
import os

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("kafka_to_timescale")
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "system-metrics")
PG_HOST = os.getenv("PG_HOST", "localhost")
PG_PORT = os.getenv("PG_PORT", "5432")
PG_DB = os.getenv("PG_DB", "metricsdb")
PG_USER = os.getenv("PG_USER", "tsdb_user")
PG_PASS = os.getenv("PG_PASS", "tsdb_pass")

consumer = KafkaConsumer(
    KAFKA_TOPIC,
    bootstrap_servers=KAFKA_BOOTSTRAP,
    value_deserializer=lambda m: json.loads(m.decode("utf-8")),
    auto_offset_reset="earliest",          # FIXED: read from beginning
    enable_auto_commit=True,
    consumer_timeout_ms=2000
)

def pg_connect():
    conn = psycopg2.connect(
        host=PG_HOST,
        port=PG_PORT,
        dbname=PG_DB,
        user=PG_USER,
        password=PG_PASS
    )
    conn.autocommit = True
    return conn

INSERT_SQL = """
INSERT INTO system_metrics (ts, cpu_overall, cpu_per_core, memory, disk, network, raw)
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""

def normalize_ts(ts_str: str):
    try:
        dt = datetime.fromisoformat(ts_str)
    except Exception:
        dt = datetime.utcnow()

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    return dt

def run():
    conn = pg_connect()
    cur = conn.cursor()

    logger.info("Connected to TimescaleDB at %s:%s/%s", PG_HOST, PG_PORT, PG_DB)
    logger.info("Listening to Kafka topic '%s' at %s", KAFKA_TOPIC, KAFKA_BOOTSTRAP)

    try:
        while True:
            for msg in consumer:
                metrics = msg.value

                # DEBUG: show incoming message
                print("→ GOT MESSAGE:", metrics)

                ts_raw = metrics.get("timestamp")
                ts = normalize_ts(ts_raw)

                cpu = metrics.get("cpu", {})
                memory = metrics.get("memory")
                disk = metrics.get("disk")
                network = metrics.get("network")

                try:
                    cur.execute(
                        INSERT_SQL,
                        (
                            ts,
                            cpu.get("overall"),
                            Json(cpu.get("per_core")),
                            Json(memory),
                            Json(disk),
                            Json(network),
                            Json(metrics)
                        )
                    )
                    print("✓ INSERTED ROW")
                except Exception as e:
                    print("❌ DB INSERT ERROR:", e)
                    raise   # Important — stops hiding DB errors

            time.sleep(0.1)

    except KeyboardInterrupt:
        logger.info("Shutting down consumer...")

    finally:
        consumer.close()
        cur.close()
        conn.close()


if __name__ == "__main__":
    run()