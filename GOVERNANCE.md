# GOVERNANCE.md — Epistemic Verification, Roles & Attestation Protocol

This document governs human and agent verification of claims across Ring 0 (`data/`) and Ring 3 (`overlays/<actor_id>/`) in the Kristallquarz / Geraffelstein civic observability infrastructure.

---

## §1 Ring 0 Public Commons vs. Ring 3 Actor Authority
- **Ring 0 (`@civic-core-maintainers`):** Shared public-data commons (`ontology/`, `data/`, `src/adapters/`, `src/faktenfassade.py`, `src/cold_store.py`, `static/geo/`, `docs/`). Attestations here validate strictly factual extraction, schema conformance, and public source provenance.
- **Ring 3 (`@overlay-<actor_id>`):** Actor-scoped overlays (`overlays/<actor_id>/`, e.g. `overlays/example-civic/`), statistical proposers (`src/proposers/`), and interpretive policy claims. Actors control their own overlays provided they obey Ring-0 schemas, read-only Ring-0 DB access, licensing bounds, and `GOVERNANCE.md` review gates.
- Ring 0 never accepts Ring-3 normative labels or policy recommendations as commons truth.

---

## §2 Separation of Duties & Pseudonymous Handles
Every transition beyond raw `extracted` ingestion obeys strict separation of duties:
- **Author / Proposer (`proposed_by`) vs. Attester (`attested_by`):** `attested_by != proposed_by`. Self-attestation is invalid.
- **Tier-2 Seconder (`seconded_by`):** Must be strictly distinct from both `proposed_by` and `attested_by` (`len({proposed_by, attested_by, seconded_by}) == 3`).
- **Dispute Reviewer:** Any reviewer adjudicating a `disputed` claim must be strictly disjoint from `{proposed_by, attested_by, seconded_by}`.
- **Pseudonymous Handles Only:** Git ledgers, CODEOWNERS audits, and attestation events record pseudonymous handles matching `rev:<region>-<nn>` (e.g., `rev:wi-01`, `rev:wi-02`) mapped via `KEYRING.md` — **never** legal civil names or personal email addresses.

---

## §3 Verification Tiers
| Tier | Scope | Required Approvers | Mandatory Artifacts |
| :--- | :--- | :--- | :--- |
| **Tier 0** | Raw `extracted` ingestion from automated adapters/seeds (`status="extracted"`, `konfidenz < 1.0`, e.g. `0.95` — never `"verified"`) | Automated driver + schema gate | `source_url`, `retrieved_at`, `http_status`, `content_sha256` |
| **Tier 1** | Standard Ring-0 entity/fact attestation & non-high-impact hypotheses | **1 independent Attester** (`attested_by != proposed_by`) | `evidence_urls`, `evidence_hashes`, `rationale` |
| **Tier 2** | **High-impact claims:** fiscal snapshots, `Substanzverzehr` / `INFRA_CUT`, contested/disputed claims, or claims feeding public reports/motions | **2 independent Reviewers** (`attested_by` + `seconded_by`, pairwise distinct from `proposed_by`) | Dual-signed JSONL event, `evidence_hashes`, `archive_urls`, `rationale`, human sign-off |

---

## §4 Append-Only Attestation Ledgers
Attestation decisions are appended (never rewritten in place; corrections append a new event referencing `supersedes_event_id`) to yearly JSONL ledgers:
- **Ring 0:** `data/attestations/YYYY.jsonl`
- **Ring 3:** `overlays/<actor_id>/attestations/YYYY.jsonl`

Each line MUST be formatted as canonical compact JSON (RFC 8785 JCS: `separators=(",", ":")`, `sort_keys=True`, `ensure_ascii=False`, Unicode NFC) containing all 15 canonical schema fields:

| Field | Type | Constraints / Values |
| :--- | :--- | :--- |
| `event_id` | string | Deterministic unique event ID (e.g., `att:2026:000001`) |
| `supersedes_event_id` | string \| null | Prior `event_id` superseded by this entry, else `null` |
| `claim_id` | string | Target claim / fact / snapshot identifier |
| `tier` | integer | `1` or `2` |
| `decision` | string | `"attested"` \| `"rejected"` \| `"disputed"` |
| `proposed_by` | string | Handle `rev:<region>-<nn>` |
| `attested_by` | string | Handle `rev:<region>-<nn>` (`!= proposed_by`) |
| `seconded_by` | string \| null | Handle `rev:<region>-<nn>` (required & distinct for `tier == 2`; `null` for `tier == 1`) |
| `coi_declared` | boolean | Conflict-of-interest declaration for reviewer(s) |
| `coi_note` | string \| null | Required explanation if `coi_declared == true`, else `null` |
| `evidence_urls` | array[string] | Primary official URLs supporting the decision |
| `evidence_hashes` | array[string] | Corresponding lowercase hex digests (`sha256:<64-hex>`) |
| `archive_urls` | array[string] | Optional web-archive snapshots (`[]` if none) |
| `rationale` | string | Concise, verifiable justification referencing primary evidence |
| `created_at_utc` | string | ISO-8601 UTC timestamp (`YYYY-MM-DDTHH:MM:SSZ`) |

### Example Ledger Line (Compact JCS)
```json
{"archive_urls":["https://web.archive.org/example"],"attested_by":"rev:wi-01","claim_id":"claim:wi:2026:haushalt:001","coi_declared":false,"coi_note":null,"created_at_utc":"2026-12-16T22:00:00Z","decision":"attested","event_id":"att:2026:000001","evidence_hashes":["sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],"evidence_urls":["https://www.wiesbaden.de/haushalt"],"proposed_by":"rev:wi-02","rationale":"Haushaltsansatz gegen beschlossenen Nachtragsplan geprueft.","seconded_by":"rev:wi-03","supersedes_event_id":null,"tier":2}
```

---

## §5 Conflict of Interest (COI) Recusal
- Any reviewer with a direct personal, financial, employment, or organizational stake in the outcome of a contested claim must set `coi_declared: true` and document it in `coi_note`.
- Setting `coi_declared: true` **forbids** that handle from serving as `attested_by` or `seconded_by` for that claim; the review must pass to an unconflicted reviewer.

---

## §6 Dispute Triage (72h SLA)
- Any disputed claim logs a `decision: "disputed"` event in the applicable `YYYY.jsonl` ledger and halts promotion into downstream public reports or Ring-3 motion drafts.
- An independent Dispute Reviewer disjoint from `{proposed_by, attested_by, seconded_by}` must acknowledge and triage the dispute within **72 hours** (`attested` if upheld with supplemental evidence hashes, `rejected` or `superseded` otherwise).

---

## §7 Cryptographic Commit Signing
- All commits modifying `AGENTS.md`, `GOVERNANCE.md`, `LICENSING.md`, `KEYRING.md`, `data/attestations/`, or `overlays/*/attestations/` must be cryptographically signed (SSH `ssh-ed25519` or GPG) using keys registered in `KEYRING.md`.
- Unsigned or unmapped commits touching governance or ledger paths fail CI / maintainer promotion gates.
