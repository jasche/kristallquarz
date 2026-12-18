# Kristallquarz — Public Ring-0 Civic Observability Specification & Situation Room

Kristallquarz is an open-source, non-commercial, party-agnostic **municipal observability & parliamentary knowledge specification and situation room viewer**.

It defines the public data contracts, schemas, sample cold-state datasets, boundary layers, and zero-build MapLibre situation room viewer for municipal transparency.

---

## 1. Directory Structure
- `schemas/`: Draft 2020-12 JSON Schemas for root manifests, territory shards, ontology manifests, and attestation events.
- `ontology/`: Core public-domain municipal ontology definitions (`ontology/manifest.json`).
- `data/sample/`: Deterministic sample datasets (`data/sample/manifest.json`, `data/sample/territories/*.json`).
- `overlays/example-civic/`: Reference Ring-3 civic overlay demonstration.
- `static/geo/`: Official administrative boundary GeoJSON files (`bundeslaender.geo.json`, `kreise.geo.json`, `wiesbaden_ortsbezirke.geo.json`).
- `schema.sql`: Core SQLite schema for public entities, facts, sources, and observability status.
- `report.html`: Zero-build single-page application situation room viewer powered by MapLibre GL JS.
- `LICENSE`: Apache License Version 2.0.
- `GOVERNANCE.md`: Multi-agent constitution and cryptographic ring boundaries.
- `LICENSING.md`: Data rights, ODbL collective database isolation, and privacy rules.
- `scripts/validate_crystal.py`: Standalone Python stdlib offline validator.

---

## 2. Quick Start & Local Viewer

Start a local HTTP server in this directory:
```bash
python3 -m http.server 8000
```
Open `http://localhost:8000/report.html` in your browser.

---

## 3. Validation

Run the offline validation suite (requires Python 3.11+ stdlib only):
```bash
python3 scripts/validate_crystal.py
```
