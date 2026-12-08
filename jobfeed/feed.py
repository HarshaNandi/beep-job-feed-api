
"""Tiny job feed for freshers. Load, clean, deduplicate, and search jobs."""

import json
import re
from datetime import datetime, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())


def min_years(experience):
    """Smallest number of years accepted; fresher/internship = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _clean_url(url):
    """Remove tracking parameters for URL comparison."""
    parts = urlsplit(url.strip())
    params = [
        (k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if not k.lower().startswith("utm_")
    ]
    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path,
        urlencode(sorted(params)),
        ""
    ))


def dedupe(jobs):
    """Remove repeated company/title/city posts, ignoring case."""
    seen, out = set(), []

    for j in jobs:
        key = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]).casefold(),
        )
        if key not in seen:
            seen.add(key)
            out.append(j)

    return out


def fresher_feed(jobs):
    return [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
        if is_fresher(j)
    ]


def _date_key(job):
    """Return a sortable UTC timestamp, with missing dates last."""
    value = job.get("posted_on") or job.get("posted_at") or job.get("posted_date") or job.get("date")
    if not value:
        return float("-inf")

    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except (ValueError, TypeError, OverflowError):
        return float("-inf")


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and title; return newest posts first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
    ]

    if city:
        target = normalize_city(city).casefold()
        results = [
            j for j in results
            if j["city"].casefold() == target
        ]

    if role_contains:
        query = role_contains.strip().casefold()
        results = [
            j for j in results
            if query in j["title"].casefold()
        ]

    return sorted(results, key=_date_key, reverse=True)

from datetime import datetime, timezone


def _date_key(job):
    value = (
        job.get("posted_on") or job.get("posted_at")
        or job.get("posted_date")
        or job.get("date")
    )

    if not value:
        return float("-inf")

    try:
        dt = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except (ValueError, TypeError, OverflowError):
        return float("-inf")


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Search jobs by city and role, newest first."""

    results = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
    ]

    if city:
        target = normalize_city(city).casefold()
        results = [
            job for job in results
            if job["city"].casefold() == target
        ]

    if role_contains:
        query = role_contains.strip().casefold()
        results = [
            job for job in results
            if query in job["title"].casefold()
        ]

    return sorted(results, key=_date_key, reverse=True)

from datetime import datetime, timezone


def _date_key(job):
    value = (
        job.get("posted_on") or job.get("posted_at")
        or job.get("posted_date")
        or job.get("date")
    )

    if not value:
        return float("-inf")

    try:
        dt = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except (ValueError, TypeError, OverflowError):
        return float("-inf")


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role, newest first."""

    results = (
        fresher_feed(jobs)
        if fresher_only
        else [
            dict(j, city=normalize_city(j["city"]))
            for j in dedupe(jobs)
        ]
    )

    if city:
        target = normalize_city(city).casefold()
        results = [
            j for j in results
            if j["city"].casefold() == target
        ]

    if role_contains:
        query = role_contains.strip().casefold()
        results = [
            j for j in results
            if query in j["title"].casefold()
        ]

    return sorted(results, key=_date_key, reverse=True)
