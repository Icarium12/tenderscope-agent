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

SHORT_TEXT = 16000  # characters that fit in one request without retrieval

def select_context(text):
    """Keep short documents whole and retrieve the useful parts of long ones."""
    return text if len(text) <= SHORT_TEXT else retrieve(text)

def retrieve(text):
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
    return "\n\n[...]\n\n".join(picked)

def extract_from_text(text):
    return extract_tender(retrieve(text))

def extract_from_pdf(url):
    return extract_from_text(load_pdf(url))

if __name__ == "__main__":
    print(extract_from_pdf(sys.argv[1]).model_dump_json(indent=2))