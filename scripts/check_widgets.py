"""Validate a synthetic/consumer widget evidence contract. No runtime data."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = {"ios", "ipados", "macos", "android", "windows", "linux", "web", "watchos", "visionos"}
FALLBACK = {"open_app", "open_library", "open_search", "open_camera", "open_review", "open_challenge"}
READY = FALLBACK | {"resume_in_app", "resume_playback"}
DISPLAY = {"appIdentity", "actionLabel", "statusLabel"}
LANGUAGES = {item["uiTag"] for item in json.loads((ROOT / "docs/LANGUAGES.json").read_text())["languages"]}
CHECKS = {"source", "hostBuild", "hostLifecycle", "accessibility", "localization"}
STATES = {"empty", "stale", "ready"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact(value, fields, label):
    require(isinstance(value, dict) and set(value) == set(fields), f"{label}: unexpected or missing fields")


def validate(data):
    exact(data, {"schemaVersion", "edition", "platform", "surface", "status", "privacy",
                 "refresh", "states", "evidence", "receipts", "layout", "locales"}, "manifest")
    require(type(data["schemaVersion"]) is int and data["schemaVersion"] == 1, "unsupported schema")
    require(isinstance(data["edition"], str) and re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,79}", data["edition"]),
            "edition must be a generic identifier")
    require(data["platform"] in PLATFORMS, "unknown platform")
    require(data["surface"] in {"native_system", "in_app", "unavailable"}, "unknown surface")
    require(data["status"] in {"candidate", "verified", "pending"}, "unknown status")
    require(data["privacy"] == "generic_only", "private glance content not supported by v1")
    require(data["refresh"] in {"none", "event_driven"}, "periodic refresh not supported by v1")
    exact(data["evidence"], CHECKS, "evidence")
    require(all(v in {"verified", "missing", "not_applicable"} for v in data["evidence"].values()),
            "invalid evidence state")
    exact(data["receipts"], {key for key, value in data["evidence"].items() if value == "verified"}, "receipts")
    require(all(isinstance(v, str) and re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,79}", v) for v in data["receipts"].values()),
            "verified checks need generic receipt IDs, not private URLs or logs")
    exact(data["layout"], {"compact", "expanded"}, "layout")
    require(all(type(v) is bool for v in data["layout"].values()), "layout flags must be boolean")
    locales = data["locales"]
    require(isinstance(locales, list) and all(isinstance(v, str) and v in LANGUAGES for v in locales),
            "unknown locale")
    require(len(locales) == len(set(locales)), "duplicate locale")
    if data["surface"] == "unavailable":
        require(data["status"] == "pending" and data["states"] == {} and data["refresh"] == "none"
                and not any(data["layout"].values()) and not locales,
                "unavailable surface cannot claim actions or verification")
        require(not any(v == "verified" for v in data["evidence"].values()),
                "unavailable surface cannot claim verified execution")
        return
    require(data["layout"]["compact"] and "en" in locales, "compact layout and English fallback required")
    require(data["status"] != "pending", "pending host must use unavailable surface")
    require(not (data["platform"] == "web" and data["surface"] == "native_system"),
            "web is not a native system widget host")
    exact(data["states"], STATES, "states")
    for state, rule in data["states"].items():
        exact(rule, {"labelKey", "display", "primaryAction", "explicitTap", "resolveAtExecution"}, state)
        require(isinstance(rule["labelKey"], str) and re.fullmatch(r"widget\.[A-Za-z][A-Za-z0-9.]{0,79}", rule["labelKey"]),
                f"{state}: use generic localization key, not display content")
        fields = rule["display"]
        require(isinstance(fields, list) and all(isinstance(field, str) and field in DISPLAY for field in fields),
                f"{state}: private or unknown display field")
        require(len(fields) == len(set(fields)) and {"appIdentity", "actionLabel"} <= set(fields),
                f"{state}: display needs generic app identity and action")
        require(rule["primaryAction"] in (READY if state == "ready" else FALLBACK),
                f"{state}: unsafe action or resume without state")
        require(rule["explicitTap"] is True and rule["resolveAtExecution"] is True,
                f"{state}: action must be explicit and revalidated")
    if data["status"] == "verified":
        require(set(locales) == LANGUAGES, "verified suite coverage requires current language manifest")
        require(all(data["evidence"][check] == "verified" for check in CHECKS),
                "verified claims require actual host build/lifecycle, accessibility, localization and source evidence")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=ROOT / "fixtures/widget-evidence.json")
    args = parser.parse_args()
    try:
        validate(json.loads(args.path.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError) as error:
        parser.exit(1, f"widget contract invalid: {error}\n")
    print("widget evidence contract valid (semantic checks only)")


if __name__ == "__main__":
    main()
