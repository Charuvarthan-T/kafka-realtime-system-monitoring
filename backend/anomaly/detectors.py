from backend.anomaly.rules import zscore_anomaly, iqr_anomaly, ewma_anomaly

def detect_anomaly(values):

    return {
        "zscore": zscore_anomaly(values),
        "iqr": iqr_anomaly(values),
        "ewma": ewma_anomaly(values),
        "is_anomaly": (
            zscore_anomaly(values)
            or iqr_anomaly(values)
            or ewma_anomaly(values)
        )
    }
