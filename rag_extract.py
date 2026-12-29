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
    "payment terms, advance payment, price adjustment, subcontracting, insurance",
    "technical specifications and quantity, schedule of requirements",
]

def extract_from_text(text):
    if not text.strip():
        raise ValueError("No text found")
    chunks = chunk(text)

    picked = [chunks[0]]
    with connect() as conn:
        doc_id = ingest(conn, chunks)
        for question in QUESTIONS:
            for hit in hybrid_search(conn, doc_id, question, k=3):
                if hit not in picked:
                    picked.append(hit)

    print(f"Using {len(picked)} of {len(chunks)} chunks")
    return extract_tender("\n\n[...]\n\n".join(picked))

def extract_from_pdf(url):
    return extract_from_text(load_pdf(url))

if __name__ == "__main__":
    print(extract_from_pdf(sys.argv[1]).model_dump_json(indent=2))