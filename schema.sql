-- Quellen (z.B. PIWI, CSV, OParl)
CREATE TABLE IF NOT EXISTS quelle (
    id TEXT PRIMARY KEY,
    typ TEXT NOT NULL,          -- 'csv', 'oparl', 'scraping', 'manuell'
    url TEXT,
    lizenz TEXT,
    stand TEXT,
    abgerufen_am TEXT NOT NULL
);

-- Entitäten (Personen, Anträge, Ortsbezirke, etc.)
CREATE TABLE IF NOT EXISTS entitaet (
    id TEXT PRIMARY KEY,
    typ TEXT NOT NULL,          -- 'person', 'antrag', 'ortsbezirk', ...
    name TEXT,
    quelle_id TEXT REFERENCES quelle(id),
    erstellt_am TEXT NOT NULL,
    ags TEXT,
    source_url TEXT,
    raw_payload TEXT,
    content_sha256 TEXT,
    aktualisiert_am TEXT
);

-- Fakten (Die eigentlichen Verknüpfungen und Daten)
CREATE TABLE IF NOT EXISTS fakt (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subjekt_id TEXT NOT NULL REFERENCES entitaet(id),
    praedikat TEXT NOT NULL,    -- 'hat_name', 'eingebracht_von', 'hat_betrag'
    objekt_id TEXT REFERENCES entitaet(id),
    objekt_wert TEXT,
    quelle_id TEXT NOT NULL REFERENCES quelle(id),
    konfidenz REAL DEFAULT 1.0,
    status TEXT DEFAULT 'verified',
    erstellt_am TEXT NOT NULL,
    source_url TEXT,
    raw_payload TEXT,
    content_sha256 TEXT
);

CREATE INDEX IF NOT EXISTS idx_fakt_subjekt ON fakt(subjekt_id);
CREATE UNIQUE INDEX IF NOT EXISTS idx_fakt_dedup
    ON fakt(subjekt_id, praedikat, COALESCE(objekt_id, ''), COALESCE(objekt_wert, ''), quelle_id);
CREATE INDEX IF NOT EXISTS idx_entitaet_ags ON entitaet(ags);

-- Amtliches AGS/ARS-Gebietsrückgrat (Territory Backbone)
CREATE TABLE IF NOT EXISTS territories (
    ags TEXT PRIMARY KEY,
    kreis_ags TEXT NOT NULL,
    ars TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    bez TEXT,
    ebene TEXT NOT NULL CHECK (ebene IN (
        'land', 'regierungsbezirk', 'landkreis', 'kreisfreie_stadt',
        'verbandsgemeinde', 'gemeinde', 'ortsbezirk'
    )),
    bundesland_ags TEXT NOT NULL,
    bundesland_name TEXT NOT NULL,
    parent_ags TEXT,
    einwohner INTEGER,
    lat REAL,
    lon REAL,
    aktualisiert_am TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_territories_kreis_ags ON territories(kreis_ags);
CREATE INDEX IF NOT EXISTS idx_territories_bundesland_ags ON territories(bundesland_ags);

-- Kommunaler Observability-Reifegrad pro Gebietskörperschaft und Datenschicht
CREATE TABLE IF NOT EXISTS observability_status (
    ags TEXT NOT NULL REFERENCES territories(ags),
    layer TEXT NOT NULL CHECK (layer IN (
        'ris_oparl', 'haushalt_csv', 'open_data', 'beteiligungen', 'news_delta'
    )),
    maturity TEXT NOT NULL DEFAULT 'UNSCANNED' CHECK (maturity IN (
        'UNSCANNED', 'L0_BLIND', 'L1_SILO_PDF', 'L2_AGGREGIERT', 'L3_OPEN_API'
    )),
    confidence TEXT NOT NULL DEFAULT 'verified' CHECK (confidence IN (
        'verified', 'extracted', 'attested', 'hypothesis', 'conflict'
    )),
    vendor_system TEXT,
    source_url TEXT,
    http_status INTEGER,
    content_sha256 TEXT,
    gap_reason TEXT,
    entity_count INTEGER NOT NULL DEFAULT 0,
    raw_payload TEXT,
    observed_at TEXT NOT NULL,
    PRIMARY KEY (ags, layer)
);

CREATE INDEX IF NOT EXISTS idx_observability_layer_maturity
    ON observability_status(layer, maturity);
