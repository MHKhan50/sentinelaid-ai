"""Transparent metadata checks for humanitarian evidence; not fact verification."""
from datetime import date
from urllib.parse import urlparse

REQUIRED_FIELDS = ("publisher", "published_date", "url", "author", "summary")

def assess_record(record):
    missing = [field for field in REQUIRED_FIELDS if not str(record.get(field, "")).strip()]
    url = str(record.get("url", "")).strip()
    valid_url_shape = bool(urlparse(url).scheme in ("http", "https") and urlparse(url).netloc)
    date_value = str(record.get("published_date", "")).strip()
    valid_date_shape = False
    if date_value:
        try:
            date.fromisoformat(date_value)
            valid_date_shape = True
        except ValueError:
            pass
    checks = {
        "publisher_present": bool(str(record.get("publisher", "")).strip()),
        "date_present": bool(date_value),
        "date_format_valid": valid_date_shape,
        "url_present": bool(url),
        "url_format_valid": valid_url_shape,
        "author_present": bool(str(record.get("author", "")).strip()),
        "summary_present": bool(str(record.get("summary", "")).strip()),
    }
    passed = sum(checks.values())
    return {
        "metadata_score": round(100 * passed / len(checks)),
        "missing_fields": missing,
        "checks": checks,
        "review_required": bool(missing) or not valid_url_shape or not valid_date_shape,
        "limitation": "Metadata checks do not verify source credibility or factual accuracy.",
    }

def prepare_record(record):
    return {**record, "assessment": assess_record(record)}
