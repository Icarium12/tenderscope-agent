import io

import requests
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
import re

URL = "https://ihvnigeria.org/wp-content/uploads/2026/02/Bid-Advert-GF-N-THRIP-grant_-Supply-of-I.T.-Items-003.pdf"

model = SentenceTransformer("intfloat/multilingual-e5-small")

def load_pdf(url):
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    response.raise_for_status()
    pages = PdfReader(io.BytesIO(response.content)).pages
    return "\n".join(page.extract_text() or "" for page in pages)

def chunk(text, size=1200, overlap=200):
    step = size - overlap
    return [text[i:i + size] for i in range(0, len(text), step)]

def search(question, chunks, vectors, k=3):
    query = model.encode("query: " + question, normalize_embeddings=True)
    scores = vectors @ query
    best = scores.argsort()[::-1][:k]
    return [(float(scores[i]), chunks[i]) for i in best]


def words(text):
    return re.findall(r"\w+", text.lower())

def hybrid_search(question, chunks, vectors, k=3):
    query = model.encode("query: " + question, normalize_embeddings=True)
    by_meaning = (vectors @ query).argsort()[::-1]
    by_keyword = BM25Okapi([words(c) for c in chunks]).get_scores(words(question)).argsort()[::-1]

    points = {}
    for ranking in (by_meaning, by_keyword):
        for rank, i in enumerate(ranking):
            points[i] = points.get(i, 0) + 1 / (60 + rank)

    best = sorted(points, key=points.get, reverse=True)[:k]
    return [(points[i], chunks[i]) for i in best]

TESTS = {
    "What is the bid submission deadline?": "13/03/2026",
    "How much bid security is required?": "2.5%",
}

if __name__ == "__main__":
    chunks = chunk(load_pdf(URL))
    vectors = model.encode(["passage: " + c for c in chunks], normalize_embeddings=True)

    for question, answer in TESTS.items():
        for method in (search, hybrid_search):
            found = any(answer in text for _, text in method(question, chunks, vectors))
            print(f"{method.__name__:14} {question} {'FOUND' if found else 'MISSED'}")