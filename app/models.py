from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class Case:
    id: int
    telegram_user_id: int
    name: str
    created_at: datetime


@dataclass(slots=True)
class DocumentChunk:
    id: int
    case_id: int
    document_name: str
    page: int | None
    chunk_index: int
    text: str
