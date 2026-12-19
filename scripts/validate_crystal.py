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
    for req in ("LICENSE", "GOVERNANCE.md", "LICENSING.md", "overlays/example-civic/overlay.json"):
        p = root / req
        if not p.exists():
            print(f"[FAIL] Missing required crystal file: {req}", file=sys.stderr)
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
