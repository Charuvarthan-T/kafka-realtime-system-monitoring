import numpy as np
from backend.anomaly.utils import rolling_window, ewma


def zscore_anomaly(values, threshold=3):
    if len(values) < 5:
        return False

    mean = np.mean(values)
    std = np.std(values)

    return abs(values[-1] - mean) > threshold * std



def iqr_anomaly(values, factor=1.5):
    if len(values) < 5:
        return False

    q1 = np.percentile(values, 25)
    q3 = np.percentile(values, 75)
    iqr = q3 - q1

    lower = q1 - factor * iqr
    upper = q3 + factor * iqr

    return values[-1] < lower or values[-1] > upper


def ewma_anomaly(values, alpha=0.2, sensitivity=1.5):
    if len(values) < 5:
        return False

    smoothed = ewma(values, alpha)
    deviation = np.std(smoothed)
    return abs(values[-1] - smoothed[-1]) > sensitivity * deviation
