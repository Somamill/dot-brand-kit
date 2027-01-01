#!/usr/bin/env python3
"""Validate disabled dot. commerce proposals without contacting a store."""

import argparse
import json
from pathlib import Path
import re


def validate(document):
    if not isinstance(document, dict) or document.get("schemaVersion") != 1:
        raise ValueError("expected commerce schema version 1")
    app = document.get("app")
    proposal = document.get("proposal")
    if not isinstance(app, dict) or not isinstance(proposal, dict):
        raise ValueError("expected app and proposal objects")
    bundle_id = app.get("bundleId", "")
    if not isinstance(bundle_id, str) or not re.fullmatch(r"[\w-]+(?:\.[\w-]+)+", bundle_id, re.ASCII):
        raise ValueError("expected the existing Apple bundle ID")
    store_id = app.get("appStoreConnectId", "")
    if not isinstance(store_id, str) or not re.fullmatch(r"[1-9][0-9]*", store_id):
        raise ValueError("expected an App Store Connect app ID")
    platforms = app.get("platforms")
    if not isinstance(platforms, list) or not platforms or any(p not in ("iOS", "macOS") for p in platforms):
        raise ValueError("expected an iOS or macOS app")
    if proposal.get("status") != "disabled" or document.get("ads") != "off":
        raise ValueError("commerce proposals must keep purchases disabled and ads off")
    if proposal.get("purchaseType") != "NON_CONSUMABLE":
        raise ValueError("the initial proposal must use a non-consumable upgrade")
    if proposal.get("productId") != f"{bundle_id}.pro":
        raise ValueError("expected the proposed product ID to end in .pro")
    if proposal.get("priority") not in ("pilot", "candidate"):
        raise ValueError("expected pilot or candidate priority")
    price = proposal.get("testPriceUSD", "")
    if not isinstance(price, str) or not re.fullmatch(r"[1-9][0-9]*\.[0-9]{2}", price):
        raise ValueError("expected a positive, two-decimal test price")
    for fields, keys in ((app, ("name",)), (proposal, ("freeCore", "newPaidValue", "subscriptionGate"))):
        for key in keys:
            if not isinstance(fields.get(key), str) or not fields[key].strip():
                raise ValueError(f"expected a description in {key}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", metavar="proposal.json", type=Path, nargs="+")
    args = parser.parse_args()
    for path in args.files:
        try:
            validate(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as error:
            parser.exit(1, f"{path}: {error}\n")
        print(f"{path}: validated disabled proposal")


if __name__ == "__main__":
    main()
