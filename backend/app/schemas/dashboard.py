"""Schema dashboard — bentuk response mengikuti api.md §6."""
from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_qari: int
    total_dataset: int
    total_embedding: int
    total_recognition: int
    datasets_processing: int
