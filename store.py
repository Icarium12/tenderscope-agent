import hashlib
import os
import re

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from rank_bm25 import BM25Okapi

from search import model

load_dotenv()

DSN = os.getenv("DATABASE_URL",  "postgresql://postgres:dev@localhost:5432/tenderscope")
MODEL_NAME = "intfloat/multilingual-e5-small"


SCHEMA = """
CREATE TABLE IF NOT EXISTS chunks (
    doc_id text NOT NULL,
    chunk_no int NOT NULL,
    content text NOT NULL,
    embedding vector(384) NOT NULL,
    PRIMARY KEY (doc_id, chunk_no)
);
"""

def connect() -> psycopg.Connection:
    conn = psycopg.connect(DSN, autocommit=True)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    conn.execute(SCHEMA)
    return conn

def make_doc_id(chunks: list[str]) -> str:
    raw = MODEL_NAME + "\x00" + "\x00".join(chunks)
    return hashlib.sha256(raw.encode()).hexdigest()

def ingest(conn, chunks: list[str]) -> str:
    doc_id = make_doc_id(chunks)
    if conn.execute("SELECT 1 FROM chunks WHERE doc_id =  %s LIMIT 1", (doc_id,)).fetchone():
        return doc_id

    vectors = model.encode([f"passage: {c}" for c in chunks], normalize_embeddings=True)
    with conn.transaction(), conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO chunks VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
            [(doc_id, i, c, v) for i, (c, v) in enumerate(zip(chunks, vectors))],
        )
    return doc_id

def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())

def hybrid_search(conn, doc_id: str, query: str, k: int = 5) -> list[str]:
    qvec = model.encode(f"query: {query}", normalize_embeddings=True)

    # Semantic ranking, done by Postgres (<=> is cosine distance)
    dense = [r[0] for r in conn.execute(
        "SELECT chunk_no FROM chunks WHERE doc_id = %s ORDER BY embedding <=> %s LIMIT 20",
        (doc_id, qvec),
    )]

    # Keyword ranking, BM25 in Python
    rows = conn.execute(
        "SELECT chunk_no, content FROM chunks WHERE doc_id = %s ORDER BY chunk_no", (doc_id,)
    ).fetchall()
    if not rows:
        return []
    texts = dict(rows)
    tokens = [tokenize(content) for _, content in rows]
    q = tokenize(query)
    scores = BM25Okapi(tokens).get_scores(q)
    matches = [i for i, t in enumerate(tokens) if set(q) & set(t)]
    sparse = [rows[i][0] for i in sorted(matches, key=lambda i: -scores[i])][:20]

    # Reciprocal rank fusion
    fused: dict[int, float] = {}
    for ranking in (dense, sparse):
        for rank, chunk_no in enumerate(ranking, start=1):
            fused[chunk_no] = fused.get(chunk_no, 0.0) + 1 / (60 + rank)

    return [texts[n] for n in sorted(fused, key=fused.get, reverse=True)[:k]]