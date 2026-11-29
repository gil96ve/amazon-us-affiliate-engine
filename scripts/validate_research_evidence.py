#!/usr/bin/env python3
"""Fail-closed research gate for the affiliate engine.

Run this before any skill creates an artifact:

    python scripts/validate_research_evidence.py --asin <ASIN>

The gate never creates, uploads or modifies product data. It only reads local
evidence packs and reports whether research is complete and fresh enough.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PACKS = ROOT / "data" / "evidence_packs"
SNAPSHOTS = ROOT / "data" / "evidence_snapshots"
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
ASIN_RE = re.compile(r"[A-Z0-9]{10}\Z")
MAX_AGE = {
    "amazon.com": timedelta(days=7),
    "ftc.gov": timedelta(days=30),
}
API_MAX_AGE = timedelta(hours=24)
MANUFACTURER_MAX_AGE = timedelta(days=30)


def parse_ts(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def fresh_enough(moment: datetime | None, limit: timedelta, now: datetime) -> bool:
    return moment is not None and now - moment <= limit and now - moment >= timedelta(0)


def snapshot_matches(rel_path: Any, expected_digest: Any) -> bool:
    """Verify that a referenced local snapshot really has the declared hash."""
    if not isinstance(rel_path, str) or not rel_path:
        return False
    if not isinstance(expected_digest, str) or len(expected_digest) != 64:
        return False
    target = ROOT / rel_path
    if not target.is_file() or not target.resolve().is_relative_to(ROOT):
        return False
    return hashlib.sha256(target.read_bytes()).hexdigest() == expected_digest.lower()


def validate_pack(path: Path, now: datetime) -> list[str]:
    errors: list[str] = []
    field = str(path.relative_to(ROOT)).replace("\\", "/")
    try:
        pack = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return [f"{field}: INVALID_JSON ({type(exc).__name__})"]
    if not isinstance(pack, dict):
        return [f"{field}: INVALID_ROOT_TYPE"]

    if pack.get("schema_version") != "1.0":
        errors.append(f"{field}: SCHEMA_VERSION")
    asin = pack.get("asin")
    if not isinstance(asin, str) or not ASIN_RE.fullmatch(asin):
        errors.append(f"{field}: INVALID_ASIN")
    product_url = pack.get("product_url")
    if not isinstance(product_url, str) or f"/dp/{asin}" not in product_url:
        errors.append(f"{field}: PRODUCT_URL_INVALID")
    if pack.get("market") != "US":
        errors.append(f"{field}: MARKET_NOT_US")

    account = pack.get("account_status")
    if not isinstance(account, dict):
        errors.append(f"{field}: MISSING_FIELD account_status")
    else:
        if account.get("operator_approval") != "approved":
            errors.append(f"{field}: OPERATOR_APPROVAL_PENDING")
        if account.get("influencer_store_us") not in ("confirmed", "not_confirmed"):
            errors.append(f"{field}: INVALID_STORE_STATUS")
        if account.get("creators_api_credentials") not in ("configured", "missing"):
            errors.append(f"{field}: INVALID_CREDENTIAL_STATUS")

    api = pack.get("api_evidence")
    if not isinstance(api, dict):
        errors.append(f"{field}: MISSING_FIELD api_evidence")
    else:
        source = api.get("source")
        if source not in ("creators_api", "manufacturer_docs"):
            errors.append(f"{field}: INVALID_API_SOURCE")
        if source == "creators_api":
            if not fresh_enough(parse_ts(api.get("retrieved_at")), API_MAX_AGE, now):
                errors.append(f"{field}: STALE_API_EVIDENCE")
            expires = parse_ts(api.get("expires_at"))
            if expires is None or expires <= now:
                errors.append(f"{field}: EXPIRED_API_EVIDENCE")
            if not snapshot_matches(api.get("snapshot_path"), api.get("evidence_sha256")):
                errors.append(f"{field}: API_SNAPSHOT_MISMATCH")
        elif source == "manufacturer_docs":
            if not fresh_enough(
                parse_ts(api.get("retrieved_at")), MANUFACTURER_MAX_AGE, now
            ):
                errors.append(f"{field}: STALE_MANUFACTURER_EVIDENCE")
            if not str(api.get("source_url", "")).startswith("https://"):
                errors.append(f"{field}: MANUFACTURER_SOURCE_NOT_HTTPS")
            if not snapshot_matches(api.get("snapshot_path"), api.get("evidence_sha256")):
                errors.append(f"{field}: MANUFACTURER_SNAPSHOT_MISMATCH")
            if api.get("ai_use") != "human_reviewed_only":
                errors.append(f"{field}: MANUFACTURER_AI_USE_INVALID")
            if api.get("api_eligibility") != "not_eligible":
                errors.append(f"{field}: API_ELIGIBILITY_NOT_DOCUMENTED")
        digest = api.get("evidence_sha256")
        if not isinstance(digest, str) or len(digest) != 64:
            errors.append(f"{field}: EVIDENCE_SHA256_INVALID")

    identity = pack.get("asin_identity")
    if isinstance(identity, dict):
        if not str(identity.get("source_url", "")).startswith("https://"):
            errors.append(f"{field}: IDENTITY_SOURCE_NOT_HTTPS")
        if not fresh_enough(
            parse_ts(identity.get("retrieved_at")), timedelta(days=30), now
        ):
            errors.append(f"{field}: STALE_IDENTITY_SOURCE")
        if not snapshot_matches(
            identity.get("snapshot_path"), identity.get("evidence_sha256")
        ):
            errors.append(f"{field}: IDENTITY_SNAPSHOT_MISMATCH")
    elif identity is not None:
        errors.append(f"{field}: INVALID_IDENTITY_RECORD")

    claims = pack.get("claims")
    if not isinstance(claims, list) or not claims:
        errors.append(f"{field}: NO_CLAIMS")
    else:
        for index, claim in enumerate(claims):
            cfield = f"{field}.claims[{index}]"
            if not isinstance(claim, dict):
                errors.append(f"{cfield}: INVALID_RECORD")
                continue
            for key in ("claim", "source_url", "source_node", "retrieved_at"):
                if not claim.get(key):
                    errors.append(f"{cfield}: MISSING_FIELD {key}")
            source = claim.get("source_url")
            if isinstance(source, str) and not source.startswith("https://"):
                errors.append(f"{cfield}: SOURCE_NOT_HTTPS")
            if not fresh_enough(parse_ts(claim.get("retrieved_at")), timedelta(days=30), now):
                errors.append(f"{cfield}: STALE_CLAIM_SOURCE")
            if not snapshot_matches(claim.get("snapshot_path"), claim.get("snapshot_sha256")):
                errors.append(f"{cfield}: CLAIM_SNAPSHOT_MISMATCH")

    snapshots = pack.get("policy_snapshot")
    if not isinstance(snapshots, list) or not snapshots:
        errors.append(f"{field}: NO_POLICY_SNAPSHOT")
    else:
        for index, snapshot in enumerate(snapshots):
            sfield = f"{field}.policy_snapshot[{index}]"
            if not isinstance(snapshot, dict):
                errors.append(f"{sfield}: INVALID_RECORD")
                continue
            url = snapshot.get("url")
            if not isinstance(url, str) or not url.startswith("https://"):
                errors.append(f"{sfield}: SOURCE_NOT_HTTPS")
                continue
            host = "ftc.gov" if "ftc.gov" in url else "amazon.com"
            if not fresh_enough(
                parse_ts(snapshot.get("retrieved_at")), MAX_AGE[host], now
            ):
                errors.append(f"{sfield}: STALE_POLICY_SNAPSHOT")
            if not snapshot_matches(
                snapshot.get("snapshot_path"), snapshot.get("content_sha256")
            ):
                errors.append(f"{sfield}: POLICY_SNAPSHOT_MISMATCH")

    rights = pack.get("media_rights")
    if not isinstance(rights, list) or not rights:
        errors.append(f"{field}: NO_MEDIA_RIGHTS")
    else:
        for index, item in enumerate(rights):
            rfield = f"{field}.media_rights[{index}]"
            if not isinstance(item, dict):
                errors.append(f"{rfield}: INVALID_RECORD")
                continue
            if item.get("rights") not in (
                "operator_owned", "licensed", "written_permission"
            ):
                errors.append(f"{rfield}: INVALID_RIGHTS")
            media_path = item.get("path")
            if isinstance(media_path, str) and media_path:
                if not (ROOT / media_path).is_file():
                    errors.append(f"{rfield}: MISSING_MEDIA_ASSET")
            permission_path = item.get("permission_path")
            if item.get("rights") == "written_permission":
                if not isinstance(permission_path, str) or not (ROOT / permission_path).is_file():
                    errors.append(f"{rfield}: MISSING_PERMISSION_FILE")

    disclosure = pack.get("disclosure_plan")
    if not isinstance(disclosure, dict):
        errors.append(f"{field}: MISSING_FIELD disclosure_plan")
    else:
        if disclosure.get("exact_string") != DISCLOSURE:
            errors.append(f"{field}: DISCLOSURE_STRING_INVALID")
        if disclosure.get("placement") != "inside CTA section before affiliate link":
            errors.append(f"{field}: DISCLOSURE_PLACEMENT_INVALID")
        if disclosure.get("ai_label") not in (
            "none", "sponsored_ai_generated", "ai_assisted"
        ):
            errors.append(f"{field}: INVALID_AI_LABEL")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--asin", help="Validate only this ASIN")
    ap.add_argument("--all", action="store_true", help="Validate every local evidence pack")
    args = ap.parse_args()

    now = datetime.now(timezone.utc)
    if not PACKS.is_dir():
        print(json.dumps({"gate": "RESEARCH", "status": "BLOCKED",
                          "reason": "NO_EVIDENCE_PACKS"}, ensure_ascii=False, indent=2))
        return 2

    if args.asin:
        target = [PACKS / f"{args.asin}.json"]
        missing = [str(path.name) for path in target if not path.is_file()]
        if missing:
            print(json.dumps({"gate": "RESEARCH", "status": "BLOCKED",
                              "reason": "MISSING_EVIDENCE_PACK", "missing": missing},
                             ensure_ascii=False, indent=2))
            return 2
    else:
        target = sorted(PACKS.glob("*.json"))
        if not target:
            print(json.dumps({"gate": "RESEARCH", "status": "BLOCKED",
                              "reason": "NO_EVIDENCE_PACKS"}, ensure_ascii=False, indent=2))
            return 2

    errors: list[str] = []
    passed: list[str] = []
    for path in target:
        pack_errors = validate_pack(path, now)
        if pack_errors:
            errors.extend(pack_errors)
        else:
            passed.append(path.stem)

    report = {
        "gate": "RESEARCH",
        "status": "BLOCKED" if errors else "PASS",
        "checked": [path.stem for path in target],
        "passed": passed,
        "errors": errors,
        "note": "Amazon data is evidence for human review only; never send it to a model.",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
