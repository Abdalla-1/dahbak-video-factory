#!/usr/bin/env python3
"""Fail-closed validator for a visual-only Short repair manifest."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHORT = ROOT / "content/shorts/karat-24-vs-21"
MANIFEST = SHORT / "visual-repair-v1.json"
LOCKED = [
    SHORT / "voice.wav",
    SHORT / "script.json",
]


def validate():
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    errors = []
    if data.get("manifest_version") != "1.0":
        errors.append("manifest_version must be 1.0")
    if data.get("status") != "PROPOSED_NOT_RENDERED":
        errors.append("manifest must remain PROPOSED_NOT_RENDERED until a separate render is reviewed")
    if data.get("short_id") != "karat-24-vs-21":
        errors.append("short_id mismatch")
    locked = data.get("locked_inputs", {})
    if locked.get("must_preserve") is not True:
        errors.append("locked_inputs.must_preserve must be true")
    for key in ("approved_narration", "approved_script", "source_video"):
        if not locked.get(key):
            errors.append(f"missing locked input: {key}")
    if data.get("must_not_change") is None or len(data["must_not_change"]) < 3:
        errors.append("must_not_change must explicitly list protected production assets")
    replacements = data.get("replacements", [])
    if len(replacements) < 5:
        errors.append("expected at least five isolated visual replacements")
    ids = [item.get("id") for item in replacements]
    if len(ids) != len(set(ids)) or any(not item for item in ids):
        errors.append("replacement IDs must be present and unique")
    for item in replacements:
        for field in ("source_interval_seconds", "action", "asset", "visual"):
            if field not in item:
                errors.append(f"{item.get('id', 'unknown')}: missing {field}")
        interval = item.get("source_interval_seconds", [])
        if len(interval) != 2 or not all(isinstance(v, (int, float)) for v in interval) or interval[1] <= interval[0]:
            errors.append(f"{item.get('id', 'unknown')}: invalid source interval")
        asset = str(item.get("asset", ""))
        if asset and not (asset.startswith("images/repair/") or asset.startswith("graphics/repair/")):
            errors.append(f"{item.get('id', 'unknown')}: repair asset must live in an isolated repair directory")
    checks = data.get("acceptance_checks", [])
    if len(checks) < 7:
        errors.append("acceptance_checks must cover visual, audio, and release gates")
    rules = data.get("global_rules", [])
    required_phrases = ("Keep the approved narration", "Do not publish", "No people")
    for phrase in required_phrases:
        if not any(phrase.lower() in str(rule).lower() for rule in rules):
            errors.append(f"global_rules missing safety rule: {phrase}")
    for path in LOCKED:
        if not path.is_file() or path.stat().st_size == 0:
            errors.append(f"protected input missing or empty: {path.relative_to(ROOT)}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(replacements)} isolated visual replacements, {len(checks)} acceptance checks; approved inputs remain present and protected.")
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.parse_args()
    return validate()


if __name__ == "__main__":
    raise SystemExit(main())
