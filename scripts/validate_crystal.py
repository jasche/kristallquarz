#!/usr/bin/env python3
"""Kristallquarz offline crystal validation script (zero third-party dependencies)."""

import json
import sys
from pathlib import Path


def validate_json_syntax(root: Path) -> int:
    errors = 0
    for p in list(root.rglob("*.json")) + list(root.rglob("*.jsonld")):
        if ".git" in p.parts:
            continue
        try:
            with open(p, "r", encoding="utf-8") as f:
                json.load(f)
        except Exception as e:  # noqa: BLE001
            print(f"[FAIL] Invalid JSON syntax in {p.relative_to(root)}: {e}", file=sys.stderr)
            errors += 1
    return errors


def validate_sample_manifest(root: Path) -> int:
    manifest_path = root / "data" / "sample" / "manifest.json"
    if not manifest_path.exists():
        print(f"[FAIL] Missing {manifest_path.relative_to(root)}", file=sys.stderr)
        return 1

    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        required_keys = [
            "generated_at",
            "mode",
            "total_entities",
            "sources_summary",
            "observability_summary",
            "geo_coverage",
            "territory_files",
        ]
        for k in required_keys:
            if k not in data:
                print(f"[FAIL] data/sample/manifest.json missing required key: {k}", file=sys.stderr)
                return 1

        t_files = data.get("territory_files", {})
        for ags, rel in t_files.items():
            shard = root / "data" / "sample" / rel
            if not shard.exists():
                print(f"[FAIL] Shard {rel} referenced for AGS {ags} missing at {shard}", file=sys.stderr)
                return 1
            with open(shard, "r", encoding="utf-8") as sf:
                s_data = json.load(sf)
            if "budget_tree" in s_data:
                bt = s_data["budget_tree"]
                if not (isinstance(bt.get("konfidenz"), (int, float)) and bt.get("konfidenz", 1.0) < 1.0):
                    print(f"[FAIL] Shard {rel} budget_tree has konfidenz >= 1.0", file=sys.stderr)
                    return 1
                if len(bt.get("content_sha256", "")) != 64:
                    print(f"[FAIL] Shard {rel} budget_tree has invalid content_sha256", file=sys.stderr)
                    return 1
                if not isinstance(bt.get("dezernate"), list) or len(bt.get("dezernate")) == 0:
                    print(f"[FAIL] Shard {rel} budget_tree has empty/missing dezernate", file=sys.stderr)
                    return 1
                if "source_endpoints" in s_data:
                    eps = s_data["source_endpoints"]
                    ep_items = list(eps.values()) if isinstance(eps, dict) else (eps if isinstance(eps, list) else None)
                    if ep_items is None:
                        print(f"[FAIL] Shard {rel} has invalid source_endpoints", file=sys.stderr)
                        return 1
                    for ep in ep_items:
                        if not isinstance(ep, dict) or ep.get("channel") not in ("opendata", "piwi", "oparl", "ris"):
                            print(f"[FAIL] Shard {rel} has invalid source_endpoint entry", file=sys.stderr)
                            return 1
                ref_req = ("entity_id", "title", "date", "source_system", "source_url", "edge_status")
                nodes_to_check = []
                for dez in bt.get("dezernate", []):
                    nodes_to_check.append(dez)
                    for amt in dez.get("aemter", []) if isinstance(dez, dict) else []:
                        nodes_to_check.append(amt)
                        for pg in amt.get("produktgruppen", []) if isinstance(amt, dict) else []:
                            nodes_to_check.append(pg)
                for node in nodes_to_check:
                    if not isinstance(node, dict) or "decision_refs" not in node:
                        continue
                    refs = node["decision_refs"]
                    if not isinstance(refs, list) or len(refs) > 8:
                        print(f"[FAIL] Shard {rel} budget_tree has invalid decision_refs array", file=sys.stderr)
                        return 1
                    for ref in refs:
                        if not isinstance(ref, dict):
                            print(f"[FAIL] Shard {rel} decision_refs item is not an object", file=sys.stderr)
                            return 1
                        if "raw_payload" in ref:
                            print(f"[FAIL] Shard {rel} decision_refs item leaked raw_payload", file=sys.stderr)
                            return 1
                        if any(rk not in ref for rk in ref_req):
                            print(f"[FAIL] Shard {rel} decision_refs item missing required key", file=sys.stderr)
                            return 1
                        if ref.get("edge_status") not in ("extracted", "hypothesis"):
                            print(f"[FAIL] Shard {rel} decision_refs item has invalid edge_status", file=sys.stderr)
                            return 1
                        if ref.get("source_system") not in ("PIWi", "OParl"):
                            print(f"[FAIL] Shard {rel} decision_refs item has invalid source_system", file=sys.stderr)
                            return 1
            if "paper_trails" in s_data:
                trails = s_data["paper_trails"]
                if not isinstance(trails, list):
                    print(f"[FAIL] Shard {rel} paper_trails is not a list", file=sys.stderr)
                    return 1
                for trail in trails:
                    if not isinstance(trail, dict) or "raw_payload" in trail:
                        print(f"[FAIL] Shard {rel} contains invalid paper_trail entry", file=sys.stderr)
                        return 1
                    if not str(trail.get("amt_ref") or "").startswith("urn:kristallquarz:"):
                        print(f"[FAIL] Shard {rel} paper_trail has invalid amt_ref", file=sys.stderr)
                        return 1
                    pg_ref = trail.get("produktgruppe_ref")
                    if pg_ref is not None and not str(pg_ref).startswith("urn:kristallquarz:"):
                        print(f"[FAIL] Shard {rel} paper_trail has invalid produktgruppe_ref", file=sys.stderr)
                        return 1
                    guards = trail.get("false_positive_guards")
                    if guards is not None and (not isinstance(guards, list) or not all(isinstance(g, str) for g in guards)):
                        print(f"[FAIL] Shard {rel} paper_trail has invalid false_positive_guards", file=sys.stderr)
                        return 1
                    for ms in trail.get("milestones") or []:
                        if not isinstance(ms, dict) or "raw_payload" in ms:
                            print(f"[FAIL] Shard {rel} paper_trail milestone invalid or leaked raw_payload", file=sys.stderr)
                            return 1
                        if ms.get("edge_status") not in ("extracted", "hypothesis"):
                            print(f"[FAIL] Shard {rel} paper_trail milestone invalid edge_status", file=sys.stderr)
                            return 1
                        konf = ms.get("konfidenz")
                        if not isinstance(konf, (int, float)) or konf < 0 or konf >= 1.0:
                            print(f"[FAIL] Shard {rel} paper_trail milestone has konfidenz >= 1.0", file=sys.stderr)
                            return 1
                        sha = ms.get("content_sha256")
                        if sha is not None and (not isinstance(sha, str) or len(sha) != 64):
                            print(f"[FAIL] Shard {rel} paper_trail milestone has invalid content_sha256", file=sys.stderr)
                            return 1
    except Exception as e:  # noqa: BLE001
        print(f"[FAIL] Error validating sample manifest: {e}", file=sys.stderr)
        return 1

    return 0


def validate_geojson_layers(root: Path) -> int:
    geo_dir = root / "static" / "geo"
    if not geo_dir.exists():
        print("[FAIL] Missing static/geo directory", file=sys.stderr)
        return 1

    errors = 0
    for name in ("bundeslaender.geo.json", "kreise.geo.json", "wiesbaden_ortsbezirke.geo.json"):
        p = geo_dir / name
        if not p.exists():
            print(f"[FAIL] Missing GeoJSON layer: {p.relative_to(root)}", file=sys.stderr)
            errors += 1
            continue
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("type") != "FeatureCollection" or "features" not in data:
                print(f"[FAIL] {name} is not a valid FeatureCollection", file=sys.stderr)
                errors += 1
        except Exception as e:  # noqa: BLE001
            print(f"[FAIL] Error reading {name}: {e}", file=sys.stderr)
            errors += 1

    return errors


def validate_index_html(root: Path) -> int:
    report = root / "index.html"
    if not report.exists():
        print("[FAIL] Missing index.html", file=sys.stderr)
        return 1
    with open(report, "r", encoding="utf-8") as f:
        html = f.read()
    if "<title>Kristallquarz" not in html and "Kristallquarz" not in html:
        print("[FAIL] index.html missing Kristallquarz title branding", file=sys.stderr)
        return 1
    return 0


def validate_required_crystal_files(root: Path) -> int:
    errors = 0
    for req in (
        "LICENSE",
        "GOVERNANCE.md",
        "LICENSING.md",
        "overlays/example-civic/overlay.json",
        "ontology/core/commitments.json",
        "schemas/pattern_card.schema.json",
    ):
        p = root / req
        if not p.exists():
            print(f"[FAIL] Missing required crystal file: {req}", file=sys.stderr)
            errors += 1

    patterns_dir = root / "ontology" / "patterns"
    if not patterns_dir.exists():
        print("[FAIL] Missing ontology/patterns directory", file=sys.stderr)
        return errors + 1
    cards = sorted(patterns_dir.glob("PAT-*.json"))
    if not cards:
        print("[FAIL] No PAT-*.json cards found in ontology/patterns/", file=sys.stderr)
        return errors + 1
    for card_path in cards:
        try:
            card = json.loads(card_path.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"[FAIL] Invalid JSON in {card_path.name}: {e}", file=sys.stderr)
            errors += 1
            continue
        if card.get("family") not in ("lifecycle", "structural", "procedural"):
            print(f"[FAIL] Invalid family in {card_path.name}", file=sys.stderr)
            errors += 1
        guards = card.get("false_positive_guards")
        if not isinstance(guards, list) or len(guards) == 0:
            print(f"[FAIL] Missing false_positive_guards in {card_path.name}", file=sys.stderr)
            errors += 1
        prereq = card.get("prerequisites") or {}
        if not isinstance(prereq.get("required_layers"), dict) or prereq.get("if_unmet_status") != "PATTERN_BLIND":
            print(f"[FAIL] Invalid prerequisites in {card_path.name}", file=sys.stderr)
            errors += 1
        ev = card.get("evidence_contract") or {}
        req_fields = ev.get("required_fields") or []
        if not (isinstance(req_fields, list) and "source_url" in req_fields and "content_sha256" in req_fields):
            print(f"[FAIL] Weak evidence_contract in {card_path.name}", file=sys.stderr)
            errors += 1
    return errors


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    print(f"Validating Kristallquarz crystal at {root}...")
    errors = 0
    errors += validate_required_crystal_files(root)
    errors += validate_json_syntax(root)
    errors += validate_sample_manifest(root)
    errors += validate_geojson_layers(root)
    errors += validate_index_html(root)

    if errors == 0:
        print("[OK] All Kristallquarz crystal validation checks passed successfully.")
        return 0
    print(f"[ERROR] Crystal validation failed with {errors} error(s).", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
