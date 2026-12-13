#!/usr/bin/env python3
"""Validate evidence records before they can be used in Dahbak scripts.

This tool does not scrape websites or invent missing fields. It validates a
normalized JSON file produced by an approved source adapter.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

PRICE_KINDS = {"gold_price", "exchange_rate", "market_data"}
ALLOWED_CONFIDENCE = {"high", "medium", "low"}


def parse_time(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required and must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be ISO-8601: {value}") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed


def validate_record(record: dict, index: int) -> list[str]:
    errors: list[str] = []
    prefix = f"record[{index}]"
    required = ("title", "url", "publisher", "published_at", "collected_at", "kind", "confidence")
    for field in required:
        if not record.get(field):
            errors.append(f"{prefix}.{field}: required")

    url = record.get("url", "")
    parsed_url = urlparse(url if isinstance(url, str) else "")
    if parsed_url.scheme != "https" or not parsed_url.netloc:
        errors.append(f"{prefix}.url: must be an absolute HTTPS URL")

    times = {}
    for field in ("published_at", "collected_at", "observed_at"):
        if record.get(field) is not None:
            try:
                times[field] = parse_time(record[field], f"{prefix}.{field}")
            except ValueError as exc:
                errors.append(str(exc))
    if "published_at" in times and "collected_at" in times:
        if times["published_at"] > times["collected_at"]:
            errors.append(f"{prefix}.published_at: cannot be after collected_at")
    if "observed_at" in times and "collected_at" in times:
        if times["observed_at"] > times["collected_at"]:
            errors.append(f"{prefix}.observed_at: cannot be after collected_at")

    if record.get("confidence") not in ALLOWED_CONFIDENCE:
        errors.append(f"{prefix}.confidence: use high, medium, or low")

    if record.get("kind") in PRICE_KINDS:
        for field in ("value", "currency", "unit", "observed_at"):
            if record.get(field) in (None, ""):
                errors.append(f"{prefix}.{field}: required for {record.get('kind')}")
        value = record.get("value")
        if value is not None:
            try:
                if float(value) <= 0:
                    raise ValueError
            except (TypeError, ValueError):
                errors.append(f"{prefix}.value: must be a positive number")
        if record.get("kind") == "gold_price" and record.get("karat") not in (18, 21, 24):
            errors.append(f"{prefix}.karat: gold price must specify 18, 21, or 24")

    if record.get("kind") == "gold_price":
        market = record.get("market")
        if market not in {"Egypt", "Global"}:
            errors.append(f"{prefix}.market: must be Egypt or Global")
        if record.get("market") == "Egypt" and not record.get("price_type"):
            errors.append(f"{prefix}.price_type: specify buy, sell, or indicative")

    if record.get("confidence") == "high" and not record.get("methodology"):
        errors.append(f"{prefix}.methodology: required for high-confidence claims")

    if not isinstance(record.get("summary", ""), str):
        errors.append(f"{prefix}.summary: must be text")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON file containing an array of evidence records")
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read valid JSON: {exc}", file=sys.stderr)
        return 2
    if not isinstance(payload, list) or not payload:
        print("ERROR: input must be a non-empty JSON array", file=sys.stderr)
        return 2

    errors = []
    for index, record in enumerate(payload):
        if not isinstance(record, dict):
            errors.append(f"record[{index}]: must be a JSON object")
        else:
            errors.extend(validate_record(record, index))
    if errors:
        print("RESEARCH EVIDENCE REJECTED")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"RESEARCH EVIDENCE VALID: {len(payload)} record(s)")
    print("Validation confirms required metadata only; it does not prove the source is truthful.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
