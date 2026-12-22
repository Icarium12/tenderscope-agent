import io
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

URLS = [
    "https://www.gouv.bj/opportunite/173/demande-renseignements-prix-acquisition-mobiliers-bureau-locaux-provisoires-sopa-s.a/",
    "https://www.gouv.bj/opportunite/176/demande-renseignements-prix-accord-cadre-commande-trois-securisation-locaux-provisoires-sopa-s.a./",
    "https://www.gouv.bj/opportunite/172/-relance-demande-renseignements-prix-accord-cadre-commande-assurance-maladie-profit-personnel-sopa-s.a/",
    "https://www.gouv.bj/opportunite/189/etablissement-deux-listes-cabinets-preselectionnes-missions-audit-interne-missions-audit-externe-investigation/",
    "https://www.gouv.bj/opportunite/120/avis-appel-offres-ouvert-international-aaoi-construction-quartier-culturel-creatif-cotonou-/",
    #English
    "https://publicprocurement.org/world-health-organization-who-invitation-to-bid-for-establishment-of-a-long-term-agreement-lta-for-the-supply-and-delivery-of-stationery-items-for-who-nigeria/",
    "https://publicprocurement.org/institute-of-human-virology-nigeria-invitation-to-bid-for-the-supply-and-installation-of-office-equipment-under-gf-n-thrip-grant/",
    "https://ihvnigeria.org/wp-content/uploads/2026/02/Bid-Advert-GF-N-THRIP-grant_-Supply-of-I.T.-Items-003.pdf",
    "https://ihvnigeria.org/wp-content/uploads/2026/08/Bid-Supply-of-Laboratory-Items-under-GF-N-THRIP-grant.pdf",
    "https://ihvnigeria.org/wp-content/uploads/2026/07/Bid-Advert-All-grants_-Supply-of-Diesel-AGO-22.Jul_.pdf",
]

Path("tenders").mkdir(exist_ok=True)

for number, url in enumerate(URLS, start=1):
    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
        response.raise_for_status()
        if url.lower().endswith(".pdf"):
            pages = PdfReader(io.BytesIO(response.content)).pages
            text = "\n".join(page.extract_text() or "" for page in pages)
        else:
            soup = BeautifulSoup(response.content, "html.parser")
            for tag in soup(["script", "style", "nav", "header", "footer"]):
                tag.decompose()
            text = soup.get_text("\n", strip=True)
            text = text.split("\nTags\n")[0]
        Path(f"tenders/{number:02}.txt").write_text(text[:12000], encoding="utf-8")
        print(number, "saved", len(text), "characters")
    except Exception as error:
        print(number, "FAILED:", error)