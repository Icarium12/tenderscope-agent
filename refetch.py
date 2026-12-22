import io
from pathlib import Path

import requests
from pypdf import PdfReader

BASE = "https://ihvnigeria.org/wp-content/uploads/2026/"
FILES = {
    "it_items": BASE + "02/Bid-Advert-GF-N-THRIP-grant_-Supply-of-I.T.-Items-003.pdf",
    "diesel": BASE + "07/Bid-Advert-All-grants_-Supply-of-Diesel-AGO-22.Jul_.pdf",
}

Path("tenders").mkdir(exist_ok=True)

for name, url in FILES.items():
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    response.raise_for_status()
    pages = PdfReader(io.BytesIO(response.content)).pages
    text = "\n".join(page.extract_text() or "" for page in pages)
    if len(text) > 12000:
        text = text[:4000] + "\n\n[...middle removed...]\n\n" + text[-8000:]
    Path(f"tenders/{name}.txt").write_text(text, encoding="utf-8")
    print(name, "saved", len(text))