"""SQLite storage and idempotent entity resolution layer."""

import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from text_utils import normalize_org_key, normalize_persian, normalize_person_key

SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS organisations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    canonical_name TEXT NOT NULL,
    normalized_name TEXT UNIQUE NOT NULL,
    national_identifier TEXT UNIQUE,
    registration_number TEXT,
    symbol TEXT
);

CREATE TABLE IF NOT EXISTS organisation_aliases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    organisation_id INTEGER NOT NULL,
    alias_name TEXT NOT NULL,
    normalized_alias TEXT NOT NULL,
    source_file TEXT NOT NULL,
    source_location TEXT NOT NULL,
    UNIQUE (organisation_id, normalized_alias, source_file),
    FOREIGN KEY (organisation_id) REFERENCES organisations(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS people (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    canonical_name TEXT NOT NULL,
    normalized_name TEXT UNIQUE NOT NULL,
    national_code TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name TEXT UNIQUE NOT NULL,
    doc_type TEXT NOT NULL,
    primary_organisation_id INTEGER,
    status TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (primary_organisation_id) REFERENCES organisations(id)
);

CREATE TABLE IF NOT EXISTS relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id INTEGER,
    organisation_id INTEGER NOT NULL,
    represented_organisation_id INTEGER,
    relationship_type TEXT NOT NULL,
    role TEXT,
    event_date TEXT,
    source_file TEXT NOT NULL,
    source_location TEXT NOT NULL,
    FOREIGN KEY (person_id) REFERENCES people(id),
    FOREIGN KEY (organisation_id) REFERENCES organisations(id),
    FOREIGN KEY (represented_organisation_id) REFERENCES organisations(id)
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_relationships_unique
ON relationships (
    COALESCE(person_id, -1),
    organisation_id,
    COALESCE(represented_organisation_id, -1),
    relationship_type,
    COALESCE(role, ''),
    COALESCE(event_date, ''),
    source_file
);

CREATE TABLE IF NOT EXISTS dates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_text TEXT NOT NULL,
    normalized_date TEXT NOT NULL,
    source_file TEXT NOT NULL,
    source_location TEXT NOT NULL,
    UNIQUE (normalized_date, source_file, source_location)
);

CREATE TABLE IF NOT EXISTS amounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_text TEXT NOT NULL,
    numeric_value REAL,
    unit TEXT,
    context TEXT,
    source_file TEXT NOT NULL,
    source_location TEXT NOT NULL,
    UNIQUE (raw_text, source_file, source_location)
);
"""


def init_db(db_path: Path) -> sqlite3.Connection:
    """Create or open SQLite database and ensure schema exists."""
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    return conn


def resolve_organisation(
    conn: sqlite3.Connection,
    name: str,
    source_file: str,
    source_location: str,
    national_id: Optional[str] = None,
    registration_number: Optional[str] = None,
    symbol: Optional[str] = None,
) -> int:
    """Resolve an organisation by national_id or normalized_name, recording its alias."""
    norm_key = normalize_org_key(name)
    display_name = normalize_persian(name)
    cur = conn.cursor()

    org_id: Optional[int] = None
    if national_id:
        row = cur.execute(
            "SELECT id FROM organisations WHERE national_identifier = ?", (national_id,)
        ).fetchone()
        if row:
            org_id = row[0]

    if org_id is None:
        row = cur.execute(
            "SELECT id, national_identifier FROM organisations WHERE normalized_name = ?",
            (norm_key,),
        ).fetchone()
        if row:
            org_id = row[0]
            if national_id and not row[1]:
                cur.execute(
                    "UPDATE organisations SET national_identifier = ? WHERE id = ?",
                    (national_id, org_id),
                )

    if org_id is None:
        cur.execute(
            """
            INSERT INTO organisations (canonical_name, normalized_name, national_identifier, registration_number, symbol)
            VALUES (?, ?, ?, ?, ?)
            """,
            (display_name, norm_key, national_id, registration_number, symbol),
        )
        org_id = cur.lastrowid
    else:
        if registration_number:
            cur.execute(
                "UPDATE organisations SET registration_number = COALESCE(registration_number, ?) WHERE id = ?",
                (registration_number, org_id),
            )
        if symbol:
            cur.execute(
                "UPDATE organisations SET symbol = COALESCE(symbol, ?) WHERE id = ?",
                (symbol, org_id),
            )

    cur.execute(
        """
        INSERT OR IGNORE INTO organisation_aliases (organisation_id, alias_name, normalized_alias, source_file, source_location)
        VALUES (?, ?, ?, ?, ?)
        """,
        (org_id, name, norm_key, source_file, str(source_location)),
    )
    return int(org_id)


def resolve_person(
    conn: sqlite3.Connection,
    name: str,
    national_code: Optional[str] = None,
) -> int:
    """Resolve a person by national_code or normalized_name."""
    norm_key = normalize_person_key(name)
    display_name = normalize_persian(name)
    cur = conn.cursor()

    if national_code:
        row = cur.execute(
            "SELECT id FROM people WHERE national_code = ?", (national_code,)
        ).fetchone()
        if row:
            return int(row[0])

    row = cur.execute(
        "SELECT id, national_code FROM people WHERE normalized_name = ?", (norm_key,)
    ).fetchone()
    if row:
        person_id = int(row[0])
        if national_code and not row[1]:
            cur.execute(
                "UPDATE people SET national_code = ? WHERE id = ?",
                (national_code, person_id),
            )
        return person_id

    cur.execute(
        "INSERT INTO people (canonical_name, normalized_name, national_code) VALUES (?, ?, ?)",
        (display_name, norm_key, national_code),
    )
    return int(cur.lastrowid)


def persist_document_extractions(conn: sqlite3.Connection, doc_result: Dict[str, Any]) -> None:
    """Persist all extracted entities and relationships for a document idempotently."""
    doc_name = doc_result["doc"]
    primary_info = doc_result.get("primary_organisation")
    extractions: List[Dict[str, Any]] = doc_result.get("extractions", [])
    cur = conn.cursor()

    primary_org_id: Optional[int] = None
    if primary_info:
        primary_org_id = resolve_organisation(
            conn,
            name=primary_info["name"],
            source_file=doc_name,
            source_location="header",
            national_id=primary_info.get("national_id"),
            registration_number=primary_info.get("registration_number"),
            symbol=primary_info.get("symbol"),
        )

    suffix = doc_name.lower().rsplit(".", 1)[-1]
    status = "processed" if primary_org_id is not None else "unattributed"
    notes = None if primary_org_id is not None else "No named organisation present in document"

    cur.execute(
        """
        INSERT INTO documents (file_name, doc_type, primary_organisation_id, status, notes)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(file_name) DO UPDATE SET
            primary_organisation_id = excluded.primary_organisation_id,
            status = excluded.status,
            notes = excluded.notes
        """,
        (doc_name, suffix, primary_org_id, status, notes),
    )

    for item in extractions:
        etype = item["type"]
        pos = str(item.get("position", ""))
        txt = item["text"]

        if etype == "organisation":
            resolve_organisation(
                conn,
                name=txt,
                source_file=doc_name,
                source_location=pos,
                national_id=item.get("national_id"),
                registration_number=item.get("registration_number"),
                symbol=item.get("symbol"),
            )
        elif etype == "person":
            resolve_person(conn, name=txt, national_code=item.get("national_code"))
        elif etype == "date":
            cur.execute(
                """
                INSERT OR IGNORE INTO dates (raw_text, normalized_date, source_file, source_location)
                VALUES (?, ?, ?, ?)
                """,
                (txt, item.get("normalized", txt), doc_name, pos),
            )
        elif etype == "amount":
            cur.execute(
                """
                INSERT OR IGNORE INTO amounts (raw_text, numeric_value, unit, context, source_file, source_location)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (txt, item.get("numeric_value"), item.get("unit"), item.get("context"), doc_name, pos),
            )
        elif etype == "relationship":
            org_id = resolve_organisation(
                conn,
                name=item["organisation_name"],
                source_file=doc_name,
                source_location=pos,
            )
            rep_org_id = None
            rep_name = item.get("represented_organisation") or item.get("related_organisation")
            if rep_name:
                rep_org_id = resolve_organisation(
                    conn,
                    name=rep_name,
                    source_file=doc_name,
                    source_location=pos,
                )
            person_id = None
            if item.get("person_name"):
                person_id = resolve_person(
                    conn,
                    name=item["person_name"],
                    national_code=item.get("person_national_code"),
                )
            cur.execute(
                """
                INSERT OR IGNORE INTO relationships (
                    person_id, organisation_id, represented_organisation_id,
                    relationship_type, role, event_date, source_file, source_location
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    person_id,
                    org_id,
                    rep_org_id,
                    item.get("relationship_type", "person_organisation"),
                    item.get("role"),
                    item.get("date"),
                    doc_name,
                    pos,
                ),
            )

    conn.commit()
