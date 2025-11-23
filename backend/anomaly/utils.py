import numpy as np

def rolling_window(values, window):
    """
    Apply a rolling window over a list of values.
    Returns an array of shape (len(values)-window+1, window)
    """
    if len(values) < window:
        return np.array([])
    arr = np.array(values)
    return np.lib.stride_tricks.sliding_window_view(arr, window)


def ewma(values, alpha=0.3):
    """
    Exponential Weighted Moving Average.
    """
    if not values:
        return []
    avg = []
    prev = values[0]
    for v in values:
        prev = alpha * v + (1 - alpha) * prev
        avg.append(prev)
    return avg
