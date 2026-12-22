# LICENSING.md — Kristallquarz / Geraffelstein Civic Infrastructure
Data Rights, Privacy, AI Act & Takedown Protocol

---

## §1 Separation of Code License and Data Licenses
- Repository source code (`src/`, `schema*.sql`, `index.html`, tests) is governed independently of ingested third-party datasets, boundary files, and municipal documents.
- **Boundary Principle:** Ingestion into `core.db` / `fakten.db` or vendoring under `static/geo/` never relicenses upstream public-sector, OpenStreetMap, parliamentary, or press materials.

---

## §2 Third-Party Data License Matrix

| Dataset / Source | Path / Identifier | Upstream License / Legal Regime | Isolation & Usage Rules |
| :--- | :--- | :--- | :--- |
| **Wiesbaden Ortsbezirke** | `static/geo/wiesbaden_ortsbezirke.geo.json` (OSM `admin_level=9`), `seed:wiesbaden_ortsbezirke_v1` (`src/adapters/ortsbezirke.py`) | **ODbL 1.0** (OpenStreetMap Contributors) | **Collective Database Isolation:** Keep OSM geometries strictly isolated inside `static/geo/wiesbaden_ortsbezirke.geo.json` (rendered as an independent MapLibre layer). **Never** merge OSM geometries or OSM-derived attributes into non-ODbL SQLite tables or BKG records. Retain OSM attribution in viewer/docs. |
| **BKG VG2500 Kreise & Länder** | `static/geo/kreise.geo.json`, `static/geo/bundeslaender.geo.json` (`src/adapters/territories_seed.py`) | **dl-de/by-2-0** (*Datenlizenz Deutschland – Namensnennung – Version 2.0*, GeoBasis-DE / BKG) | Keep official AGS/ARS join table separate from OSM polygons; include mandatory BKG source attribution (`© GeoBasis-DE / BKG`). |
| **Open Data Wiesbaden (Piveau)** | `piveau:wiesbaden_opendata`, `piveau:wiesbaden_haushalt` (`src/adapters/piveau_checker.py`, `src/adapters/piveau_haushalt.py`, `data/fiscal/06414000_budget_tree.json`) | **CC BY 4.0** (unless dataset-specific license specifies otherwise) | Preserve upstream `license` and `source_url` metadata per dataset. |
| **PIWi / OParl Municipal RIS** | `oparl:*`, `piwi:wiesbaden_links` (`src/adapters/oparl_client.py`, `src/adapters/piwi_scraper.py`, `src/adapters/piwi_pdf_parser.py`) | German Copyright Act (**UrhG**, incl. **§ 5 UrhG** *Amtliche Werke* for enacted statutes/resolutions vs. **§ 2 UrhG** for authored attachments/expert opinions) | Hash raw PDF/document bytes (`content_sha256`) before extracting structured metadata, IDs, and `source_url` links only; never persist raw full-text blobs (`> 4,000` chars) or redistribute copyrighted third-party PDFs/attachments from Git (`prune-blobs` mandatory). |
| **Press & News Sources** | Future `news_delta` / media references | German ancillary & press copyright (**§ 87f UrhG** *Presseverleger-Leistungsschutzrecht*) | Store **headline, URL, publisher/source, and UTC timestamp metadata only**. **Never** store, mirror, or redistribute full news article bodies or paywalled text in SQLite or Git. |

---

## §3 Privacy & GDPR Compliance
- **Legal Basis:** Publicly available municipal mandate, council-member, and legislative records are processed strictly under **GDPR Art. 6(1)(e)** (public interest / democratic oversight) and **Art. 9(2)(e)** (manifestly made public by the data subject), limited to official parliamentary roles.
- **No Private Scraping:** Never scrape private social media profiles, private addresses, or non-public personal dossiers.
- **Zero PII in Git:** Contributor logs, attestation ledgers, `KEYRING.md`, and `.gitea/CODEOWNERS` must use pseudonymous handles (`rev:<region>-<nn>`) and `.local` / `noreply` addresses only — never real names or private emails of volunteers.
- **No External SaaS Auth Telemetry:** Do not embed external analytics, tracking pixels, or third-party SaaS auth telemetry in `index.html` or local tooling.
- **Mandatory Art. 35 DPIA (DSFA) Gate:** Before enabling any Phase-2 multi-user public deployment involving free-text person search across jurisdictions, automated cross-source entity resolution of natural persons, or user login/accounts, a formal **GDPR Art. 35 Data Protection Impact Assessment (DSFA)** must be completed and signed off.

---

## §4 EU AI Act (Art. 50) & Human Sign-Off
- **Mandatory Transparency (EU AI Act Art. 50):** Any LLM-generated summary, editorial draft, or synthetic explanation derived from graph subgraphs must carry an explicit, visible machine- and human-readable AI-generation label.
- **Human Sign-Off Gate:** Ring-3 motion templates (`Antragsentwürfe`), public reports, and `docs/` chapters generated or assisted by LLMs require explicit human verification and pseudonymous sign-off (`GOVERNANCE.md` §3 Tier 2 where applicable) with programmatically verified citations (`entity_id`, `source_url`, `content_sha256`).

---

## §5 Takedown & Erasure Runbook (Notice & Action)
1. **SLA:** Acknowledge valid takedown, copyright (§ 87f / UrhG), or GDPR Art. 17 erasure notices within **48 hours**; execute technical remediation within **7 calendar days**.
2. **Suppression List (`data/suppression_list.json`):** Record affected URLs or canonical entity IDs using **salted SHA-256 hashes** (never re-publishing cleared PII/content in plaintext) so adapters skip re-ingestion automatically.
3. **Cold-State Tombstone:** Append a `superseded` / redaction event (`redacted_per_request_id: "<ticket-id>"`, omitting personal details) to the corresponding `YYYY.jsonl` attestation ledger and purge derived Hot-State rows/exports (`core.db`, `overlay.db`, `static/data/`).
4. **History Rewrite Last Resort (`git filter-repo`):** Only if unlawfully published personal data or protected copyright material landed in Git history and tombstone suppression is legally insufficient, coordinate a maintainer-signed history purge via `git filter-repo` and rotate affected Cold-State hashes/mirrors.
