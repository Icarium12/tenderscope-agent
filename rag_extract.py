import sys

from extract import extract_tender
from search import load_pdf, chunk
from store import connect, ingest, hybrid_search


QUESTIONS = [
    "bid submission deadline date, date limite de dépôt des offres",
    "budget or contract value, montant du marché",
    "bidder eligibility criteria, critères de qualification",
    "documents bidders must submit, pièces à fournir",
    "bid security, sealed envelope, garantie de soumission",
]

def extract_from_pdf(url):
    text = load_pdf(url)
    if not text.strip():
        raise ValueError("No text found in PDF (it may be scanned)")
    chunks = chunk(text)

    picked = [chunks[0]]  # the opening usually names the buyer and title
    with connect() as conn:
        doc_id = ingest(conn, chunks)
        for question in QUESTIONS:
            for hit in hybrid_search(conn, doc_id, question, k=3):
                if hit not in picked:
                    picked.append(hit)

    context = "\n\n[...]\n\n".join(picked)
    print(f"Using {len(picked)} of {len(chunks)} chunks")
    return extract_tender(context)

if __name__ == "__main__":
    print(extract_from_pdf(sys.argv[1]).model_dump_json(indent=2))