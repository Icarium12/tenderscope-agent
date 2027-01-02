"""Database address and the table of extracted tenders."""
import os
from datetime import date

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

load_dotenv()

DSN = os.getenv("DATABASE_URL", "postgresql://postgres:dev@localhost:5432/tenderscope")

SCHEMA = """
CREATE TABLE IF NOT EXISTS tenders (
    ref text PRIMARY KEY,
    title text NOT NULL,
    buyer text NOT NULL,
    category text NOT NULL,
    published date NOT NULL,
    deadline date NOT NULL,
    deadline_time text NOT NULL,
    pdf_url text NOT NULL,
    budget text,
    requirements jsonb NOT NULL,
    contract_terms jsonb NOT NULL,
    status text NOT NULL,
    problems jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    posted_at timestamptz
);
"""


def connect():
    conn = psycopg.connect(DSN, autocommit=True, row_factory=dict_row)
    conn.execute(SCHEMA)
    return conn


def known_refs() -> set[str]:
    with connect() as conn:
        return {row["ref"] for row in conn.execute("SELECT ref FROM tenders")}


def save_tender(notice, tender, status: str, problems: list[str]) -> None:
    with connect() as conn:
        conn.execute(
            """INSERT INTO tenders (ref, title, buyer, category, published, deadline,
                   deadline_time, pdf_url, budget, requirements, contract_terms, status, problems)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
               ON CONFLICT (ref) DO NOTHING""",
            (notice.ref, notice.title, notice.buyer, notice.category, notice.published,
             notice.deadline, notice.deadline_time, notice.pdf_url, tender.budget,
             Jsonb(tender.requirements), Jsonb(tender.contract_terms), status, Jsonb(problems)),
        )


def unposted(limit: int) -> list[dict]:
    """Checked tenders that are still open and have not been posted."""
    with connect() as conn:
        return conn.execute(
            """SELECT * FROM tenders
               WHERE status = 'ready' AND posted_at IS NULL AND deadline >= %s
               ORDER BY deadline LIMIT %s""",
            (date.today(), limit),
        ).fetchall()


def mark_posted(ref: str) -> None:
    with connect() as conn:
        conn.execute("UPDATE tenders SET posted_at = now() WHERE ref = %s", (ref,))
