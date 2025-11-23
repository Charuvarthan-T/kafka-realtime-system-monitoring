import psutil
import time

# rectified import for warnings
from datetime import datetime, timezone
import json


try:
    from kafka import KafkaProducer
    KAFKA_ENABLED = True
except ImportError:
    KAFKA_ENABLED = False


def get_cpu_usage():
    return {
        "overall": psutil.cpu_percent(interval=None),
        "per_core": psutil.cpu_percent(interval=None, percpu=True)
    }


def get_memory_usage():
    mem = psutil.virtual_memory()
    return {
        "total": mem.total,
        "available": mem.available,
        "used": mem.used,
        "free": mem.free,
        "percent": mem.percent
    }


def get_disk_usage():
    disk = psutil.disk_usage('/')
    return {
        "total": disk.total,
        "used": disk.used,
        "free": disk.free,
        "percent": disk.percent
    }


_prev_network = None
_prev_time = None


def get_network_usage():
    global _prev_network, _prev_time
    net_now = psutil.net_io_counters()
    time_now = time.time()

    if _prev_network is None:
        _prev_network = net_now
        _prev_time = time_now
        return {
            "bytes_sent_per_sec": 0,
            "bytes_recv_per_sec": 0
        }

    duration = time_now - _prev_time
    sent_per_sec = (net_now.bytes_sent - _prev_network.bytes_sent) / duration
    recv_per_sec = (net_now.bytes_recv - _prev_network.bytes_recv) / duration

    _prev_network = net_now
    _prev_time = time_now

    return {
        "bytes_sent_per_sec": sent_per_sec,
        "bytes_recv_per_sec": recv_per_sec
    }


def collect_system_metrics():
    return {
        "timestamp":datetime.now(timezone.utc).isoformat(),
        "cpu": get_cpu_usage(),
        "memory": get_memory_usage(),
        "disk": get_disk_usage(),
        "network": get_network_usage()
    }


def init_kafka():
    return KafkaProducer(
        bootstrap_servers="localhost:9092",
        value_serializer=lambda v: json.dumps(v).encode('utf-8'),
        retries=3
    )


if __name__ == "__main__":
    producer = init_kafka() if KAFKA_ENABLED else None
    print("Metrics Collector Started")
    time.sleep(1)  

    while True:
        metrics = collect_system_metrics()
        # if producer:
        #     producer.send("system-metrics", metrics)
        # else:
        #     print(metrics)
        producer.send("system-metrics", metrics)
        time.sleep(1)