"""SQLAlchemy models — see database.md. Importing this package registers all models."""

from app.core.database import Base
from app.models.admin_user import AdminUser
from app.models.app_config import AppConfig
from app.models.dataset import Dataset, DatasetSegment
from app.models.embedding import Embedding
from app.models.qari import Qari
from app.models.recognition import RecognitionHistory
from app.models.upload_log import UploadLog

__all__ = [
    "AdminUser",
    "AppConfig",
    "Base",
    "Dataset",
    "DatasetSegment",
    "Embedding",
    "Qari",
    "RecognitionHistory",
    "UploadLog",
]
