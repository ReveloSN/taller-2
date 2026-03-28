from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class LogEntry:
    level: str
    source: str
    message: str
    status: str
    related_job_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)

    def matches(self, text: str = "", level: str = "Todos", status: str = "Todos") -> bool:
        normalized_text = text.lower().strip()
        matches_text = (
            normalized_text in self.message.lower()
            or normalized_text in self.source.lower()
            or (self.related_job_id and normalized_text in self.related_job_id.lower())
            if normalized_text
            else True
        )
        matches_level = level == "Todos" or self.level == level
        matches_status = status == "Todos" or self.status == status
        return matches_text and matches_level and matches_status
