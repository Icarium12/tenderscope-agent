import sys

from extract import extract_tender
from search import load_pdf, chunk, hybrid_search, model

QUESTIONS = [
    "bid submission deadline date, date limite de dépôt des offres",
    "budget or contract value, montant du marché",
    "bidder eligibility criteria, critères de qualification",
    "documents bidders must submit, pièces à fournir",
    "bid security, sealed envelope, garantie de soumission",
]

def extract_from_pdf(url):
    chunks = chunk(load_pdf(url))
    vectors = model.encode(["passage: " + c for c in chunks], normalize_embeddings=True)

    picked = [chunks[0]]  # the opening usually names the buyer and title
    for question in QUESTIONS:
        for _, text in hybrid_search(question, chunks, vectors, k=3):
            if text not in picked:
                picked.append(text)

    context = "\n\n[...]\n\n".join(picked)
    print(f"Using {len(picked)} of {len(chunks)} chunks")
    return extract_tender(context)

if __name__ == "__main__":
    print(extract_from_pdf(sys.argv[1]).model_dump_json(indent=2))