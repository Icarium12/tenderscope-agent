import io
from pathlib import Path

import requests
from pypdf import PdfReader

URL = "https://ihvnigeria.org/wp-content/uploads/2026/08/Bid-Supply-of-Laboratory-Items-under-GF-N-THRIP-grant.pdf"

response = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
response.raise_for_status()
pages = PdfReader(io.BytesIO(response.content)).pages
text = "\n".join(page.extract_text() or "" for page in pages)

if len(text) > 12000:
    text = text[:4000] + "\n\n[...middle removed...]\n\n" + text[-8000:]

Path("tenders/08.txt").write_text(text, encoding="utf-8")
print(len(text))