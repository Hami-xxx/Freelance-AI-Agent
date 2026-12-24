import re

from urllib.parse import urlparse

from datetime import datetime, timedelta, timezone

from app.integrations.karlancer.schemas import KarlancerProjectSchema

def normalize_digits(value: str) -> str:
    translation = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789"
    )

    return value.translate(translation)


def parse_budget(value: str | int | None) -> int | None:
    if value is None:
        return None

    if isinstance(value, int):
        return value if value >= 0 else None

    normalized = normalize_digits(value=value)

    normalized = (
        normalized
        .replace(",", "")
        .replace(" ","")
        .replace("تومان","")
        .strip()
    )

    if not normalized.isdigit():
        return None

    return int(normalized)

def parse_duration(value: str | None) -> int | None:
    if not value:
        return None

    normalized = normalize_digits(value)

    parts = normalized.split()

    if len(parts) != 2:
        return None

    if parts[1] != "روز":
        return None

    if not parts[0].isdigit():
        return None

    days = int(parts[0])

    return days if days > 0 else None

def parse_project_id(project_url: str) -> str | None:
    parsed_url = urlparse(project_url)

    if parsed_url.hostname not in {
        "karlancer.com",
        "www.karlancer.com",
    }:
        return None

    path_parts = [
        part
        for part in parsed_url.path.split("/")
        if part
    ]

    if len(path_parts) != 2 or path_parts[0] != "projects":
        return None

    candidate = path_parts[-1]

    match = re.search(r"-([a-zA-Z0-9]+)$", candidate)

    if not match:
        return None

    return match.group(1)

def parse_relative_time(value: str) -> datetime | None:
    normalized = normalize_digits(value)

    now = datetime.now(timezone.utc)

    if "دقیقه پیش" in normalized:
        minutes = int(normalized.replace("دقیقه پیش", "").strip())
        return now - timedelta(minutes=minutes)

    if "ساعت پیش" in normalized:
        hours = int(normalized.replace("ساعت پیش", "").strip())
        return now - timedelta(hours=hours)

    if "روز پیش" in normalized:
        days = int(normalized.replace("روز پیش", "").strip())
        return now - timedelta(days=days)

    return None

def parse_project_data(
    raw_data: dict,
) -> KarlancerProjectSchema:

    project_url = raw_data.get("project_url")

    external_id = parse_project_id(project_url)

    if external_id is None:
        raise ValueError("Invalid Karlancer project URL")

    budget = parse_budget(raw_data.get("budget"))

    duration = parse_duration(raw_data.get("duration"))

    published_at = parse_relative_time(
        raw_data.get("created_at", "")
    )

    return KarlancerProjectSchema(
        external_id=external_id,
        title=raw_data["title"],
        description=raw_data["description"],
        budget_min=None,
        budget_max=budget,
        employer_estimated_days=duration,
        published_at=published_at,
        project_url=project_url,
    )

