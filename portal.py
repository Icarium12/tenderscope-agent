"""Find open tenders on Benin's public procurement portal."""
from dataclasses import dataclass
from datetime import date
from urllib.parse import quote

import requests

API = "https://api.marches-publics.bj/v2/api/portail/appelsoffres"
HEADERS = {"User-Agent": "Mozilla/5.0"}


@dataclass
class Notice:
    ref: str
    title: str
    buyer: str
    category: str
    published: date
    deadline: date
    deadline_time: str
    pdf_url: str


def parse_notice(item: dict) -> Notice:
    return Notice(
        ref=item["dosReference"],
        title=" ".join(item["appelsoffres"]["apoObjet"].split()),
        buyer=item["autoriteContractante"]["denomination"].strip(),
        category=item["appelsoffres"]["typemarche"]["libelle"],
        published=date.fromisoformat(item["dosDatePublication"]),
        deadline=date.fromisoformat(item["dosDateLimiteDepot"]),
        deadline_time=(item.get("dosHeurelimitedepot") or "")[:5],
        pdf_url=quote(item["dosFichier"], safe=":/%"),
    )


def open_notices() -> list[Notice]:
    """Every tender still open for bids, newest first."""
    response = requests.get(
        API, params={"page": 0, "size": 200, "search": "", "status": 1},
        headers=HEADERS, timeout=30,
    )
    response.raise_for_status()
    notices = []
    for item in response.json()["content"]:
        try:
            notices.append(parse_notice(item))
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            print("Skipped an incomplete portal entry:", item.get("dosReference"), repr(error))
    return sorted(notices, key=lambda n: n.published, reverse=True)


def download(notice: Notice) -> bytes:
    response = requests.get(notice.pdf_url, headers=HEADERS, timeout=60)
    response.raise_for_status()
    return response.content
