#!/usr/bin/env python3
"""Validate a Dahbak multimodal QA report using only the Python standard library."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

WEIGHTS = {
    "speech_visual_match": 20,
    "arabic_typography": 15,
    "audio_captions_timing": 15,
    "visual_quality_variety": 15,
    "motion_pacing": 10,
    "factual_accuracy_trust": 15,
    "cta_retention": 5,
    "technical_integrity": 5,
}
DECISIONS = {"BLOCKED", "REVISE", "PASS WITH NOTES", "PASS"}
SEVERITIES = {"BLOCKER", "MAJOR", "MINOR", "SUGGESTION"}
REQUIRED_FINDING = {
    "id", "severity", "start_seconds", "end_seconds", "observed", "expected",
    "why_it_matters", "proposed_fix", "evidence", "confidence",
    "touches_locked_asset", "approval_required",
}

def validate(report: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(report, dict):
        return ["root must be a JSON object"]
    required = {"video", "duration_seconds", "decision", "total_score", "scorecard",
                "findings", "checks_not_performed", "human_release_approval"}
    missing = required - report.keys()
    if missing:
        errors.append("missing top-level fields: " + ", ".join(sorted(missing)))
        return errors
    duration = report["duration_seconds"]
    if not isinstance(report["video"], str) or not report["video"].strip():
        errors.append("video must be a non-empty string")
    if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0:
        errors.append("duration_seconds must be a positive number")
        duration = 0
    if report["decision"] not in DECISIONS:
        errors.append("decision is not a supported value")
    if not isinstance(report["total_score"], int) or isinstance(report["total_score"], bool) or not 0 <= report["total_score"] <= 100:
        errors.append("total_score must be an integer from 0 to 100")

    scorecard = report["scorecard"]
    if not isinstance(scorecard, dict):
        errors.append("scorecard must be an object")
    else:
        if set(scorecard) != set(WEIGHTS):
            errors.append("scorecard must contain exactly: " + ", ".join(WEIGHTS))
        computed = 0
        valid_scores = True
        for key, maximum in WEIGHTS.items():
            value = scorecard.get(key)
            if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= maximum:
                errors.append(f"scorecard.{key} must be an integer from 0 to {maximum}")
                valid_scores = False
            else:
                computed += value
        if valid_scores and isinstance(report["total_score"], int) and computed != report["total_score"]:
            errors.append(f"total_score ({report['total_score']}) does not equal scorecard sum ({computed})")

    findings = report["findings"]
    if not isinstance(findings, list):
        errors.append("findings must be an array")
        findings = []
    for index, finding in enumerate(findings):
        prefix = f"findings[{index}]"
        if not isinstance(finding, dict):
            errors.append(f"{prefix} must be an object")
            continue
        missing_finding = REQUIRED_FINDING - finding.keys()
        if missing_finding:
            errors.append(f"{prefix} missing: " + ", ".join(sorted(missing_finding)))
            continue
        if finding["severity"] not in SEVERITIES:
            errors.append(f"{prefix}.severity is invalid")
        start, end = finding["start_seconds"], finding["end_seconds"]
        for field, value in (("start_seconds", start), ("end_seconds", end)):
            if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
                errors.append(f"{prefix}.{field} must be a non-negative number")
        if isinstance(start, (int, float)) and isinstance(end, (int, float)) and end < start:
            errors.append(f"{prefix}.end_seconds must be >= start_seconds")
        if isinstance(duration, (int, float)) and duration > 0 and isinstance(end, (int, float)) and end > duration:
            errors.append(f"{prefix}.end_seconds exceeds video duration")
        for field in ("id", "observed", "expected", "why_it_matters", "proposed_fix", "evidence"):
            if not isinstance(finding[field], str) or not finding[field].strip():
                errors.append(f"{prefix}.{field} must be a non-empty string")
        if finding["confidence"] not in {"high", "medium", "low"}:
            errors.append(f"{prefix}.confidence is invalid")
        if not isinstance(finding["touches_locked_asset"], bool) or not isinstance(finding["approval_required"], bool):
            errors.append(f"{prefix} locked-asset flags must be booleans")
        if finding["touches_locked_asset"] and not finding["approval_required"]:
            errors.append(f"{prefix}: locked-asset changes must require approval")

    if not isinstance(report["checks_not_performed"], list) or any(not isinstance(x, str) for x in report["checks_not_performed"]):
        errors.append("checks_not_performed must be an array of strings")
    if report["human_release_approval"] != "pending":
        errors.append("human_release_approval must remain 'pending'; QA cannot approve release")
    if report["decision"] == "PASS" and (findings or report["checks_not_performed"]):
        errors.append("PASS requires zero findings and no unchecked items; use PASS WITH NOTES or BLOCKED")
    if any(isinstance(f, dict) and f.get("severity") == "BLOCKER" for f in findings) and report["decision"] != "BLOCKED":
        errors.append("a BLOCKER finding requires decision BLOCKED")
    if any(isinstance(f, dict) and f.get("severity") == "MAJOR" for f in findings) and report["decision"] not in {"REVISE", "BLOCKED"}:
        errors.append("a MAJOR finding requires decision REVISE or BLOCKED")
    return errors

def self_test() -> int:
    sample = {
        "video": "sample.mp4", "duration_seconds": 10, "decision": "PASS",
        "total_score": 100,
        "scorecard": {key: value for key, value in WEIGHTS.items()},
        "findings": [], "checks_not_performed": [],
        "human_release_approval": "pending",
    }
    if validate(sample):
        print("self-test failed: valid report rejected", file=sys.stderr)
        return 1
    sample["total_score"] = 99
    if not validate(sample):
        print("self-test failed: inconsistent score accepted", file=sys.stderr)
        return 1
    sample["total_score"] = 100
    sample["human_release_approval"] = "approved"
    if not validate(sample):
        print("self-test failed: release approval override accepted", file=sys.stderr)
        return 1
    print("Video QA report validator self-test passed (valid and invalid cases).")
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", nargs="?", type=Path, help="QA report JSON file")
    parser.add_argument("--self-test", action="store_true", help="run built-in validator tests")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.report is None:
        parser.error("provide a report JSON path or --self-test")
    try:
        report = json.loads(args.report.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read valid JSON: {exc}", file=sys.stderr)
        return 2
    errors = validate(report)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"OK: {args.report} is a valid Dahbak QA report.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
