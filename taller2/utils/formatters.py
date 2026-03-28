from datetime import datetime
from html import escape
from typing import Optional

from utils.constants import LOG_LEVEL_COLORS, PRIORITY_COLORS, STATUS_COLORS


def format_datetime(value: Optional[datetime]) -> str:
    if value is None:
        return "-"
    return value.strftime("%Y-%m-%d %H:%M:%S")


def safe_text(value: Optional[str], default: str = "-") -> str:
    if value is None or value == "":
        return default
    return escape(str(value))


def build_badge(label: str, color: str, text_color: str = "#08131f") -> str:
    safe_label = escape(label)
    return (
        "<span style='display:inline-block;padding:4px 10px;border-radius:999px;"
        f"background:{color};color:{text_color};font-size:0.78rem;font-weight:700;'>"
        f"{safe_label}</span>"
    )


def priority_badge(priority: str) -> str:
    return build_badge(priority, PRIORITY_COLORS.get(priority, "#d9e2ec"))


def status_badge(status: str) -> str:
    return build_badge(status, STATUS_COLORS.get(status, "#d9e2ec"))


def level_badge(level: str) -> str:
    return build_badge(level, LOG_LEVEL_COLORS.get(level, "#d9e2ec"))
