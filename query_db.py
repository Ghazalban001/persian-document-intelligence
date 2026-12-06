"""Inspect the generated SQLite database and answer key entity-relationship queries."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "pipeline.db"


def main() -> None:
    if not DB_PATH.is_file():
        raise FileNotFoundError("Run the pipeline first: python run.py corpus/")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    try:
        print("=== Table Counts ===")
        for table in (
            "documents",
            "organisations",
            "organisation_aliases",
            "people",
            "relationships",
            "dates",
            "amounts",
        ):
            count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"  {table}: {count}")

        print("\n=== People Appearing in More Than One Organisation ===")
        multi_org_people = cur.execute(
            """
            SELECT p.canonical_name,
                   p.national_code,
                   COUNT(DISTINCT r.organisation_id) AS org_count,
                   GROUP_CONCAT(DISTINCT o.canonical_name) AS organisations
            FROM relationships r
            JOIN people p ON p.id = r.person_id
            JOIN organisations o ON o.id = r.organisation_id
            GROUP BY p.id
            HAVING COUNT(DISTINCT r.organisation_id) > 1
            ORDER BY org_count DESC, p.canonical_name
            """
        ).fetchall()
        for row in multi_org_people:
            print(f"  {row['canonical_name']} ({row['national_code']}): {row['org_count']} orgs -> {row['organisations']}")

        print("\n=== Organisations with Multiple Historical/Spelling Aliases ===")
        aliases = cur.execute(
            """
            SELECT o.canonical_name,
                   o.national_identifier,
                   GROUP_CONCAT(DISTINCT a.alias_name) AS aliases
            FROM organisations o
            JOIN organisation_aliases a ON a.organisation_id = o.id
            GROUP BY o.id
            HAVING COUNT(DISTINCT a.normalized_alias) > 1
            """
        ).fetchall()
        for row in aliases:
            print(f"  {row['canonical_name']} ({row['national_identifier']}): {row['aliases']}")

        print("\n=== Organisation-to-Organisation Connections ===")
        org_links = cur.execute(
            """
            SELECT o1.canonical_name AS target_org,
                   r.role,
                   o2.canonical_name AS related_org,
                   r.source_file
            FROM relationships r
            JOIN organisations o1 ON o1.id = r.organisation_id
            JOIN organisations o2 ON o2.id = r.represented_organisation_id
            WHERE r.person_id IS NULL
            ORDER BY o1.canonical_name, r.source_file
            """
        ).fetchall()
        for row in org_links:
            print(f"  {row['related_org']} --[{row['role']}]--> {row['target_org']} ({row['source_file']})")

        print("\n=== Unattributed Documents ===")
        unattr = cur.execute(
            "SELECT file_name, notes FROM documents WHERE status != 'processed'"
        ).fetchall()
        for row in unattr:
            print(f"  {row['file_name']}: {row['notes']}")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
