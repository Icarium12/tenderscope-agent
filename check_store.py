from store import connect, ingest, hybrid_search

chunks = [
    "Bid security of NGN 2,000,000 must be valid for 120 days.",
    "The supplier shall deliver 50,000 litres of diesel to the Lagos depot.",
    "Bids must be submitted no later than 15 January 2027 at 12:00 noon.",
    "Bidders must provide tax clearance certificates for the last three years.",
]

with connect() as conn:
    doc_id = ingest(conn, chunks)
    for query in ["bid security amount", "submission deadline", "fuel quantity"]:
        print(query, "->", hybrid_search(conn, doc_id, query, k=1)[0])

    count = conn.execute(
        "SELECT count(*) FROM chunks WHERE doc_id = %s", (doc_id,)
    ).fetchone()[0]
    print("rows stored:", count)