from statistics import median
from math import isfinite

def score(history, value, floor=0.1):
    if not history or floor <= 0 or not all(isfinite(x) for x in [*history,value,floor]):
        raise ValueError("invalid telemetry")
    center = median(history)
    mad = median(abs(x-center) for x in history)
    return abs(value-center)/max(1.4826*mad,floor)

def alert(history,value,threshold=6):
    return score(history,value)>=threshold
