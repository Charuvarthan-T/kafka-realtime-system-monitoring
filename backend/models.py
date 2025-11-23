from pydantic import BaseModel
from typing import List, Dict

class Metric(BaseModel):
    timestamp: str
    cpu_overall: float
    cpu_per_core: List[float]
    memory: Dict[str, float]
    disk: Dict[str, float]
    network: Dict[str, float]
