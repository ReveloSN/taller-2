from models.log_entry import LogEntry


class LogService:
    def __init__(self) -> None:
        self.entries: list[LogEntry] = []

    def add(
        self,
        level: str,
        source: str,
        message: str,
        status: str,
        related_job_id: str | None = None,
    ) -> None:
        self.entries.append(
            LogEntry(
                level=level,
                source=source,
                message=message,
                status=status,
                related_job_id=related_job_id,
            )
        )

    def clear(self) -> None:
        self.entries.clear()

    def filter_entries(
        self,
        text: str = "",
        level: str = "Todos",
        status: str = "Todos",
    ) -> list[LogEntry]:
        return [
            entry
            for entry in self.entries
            if entry.matches(text=text, level=level, status=status)
        ]

    def latest(self, limit: int = 100) -> list[LogEntry]:
        return self.entries[-limit:]
