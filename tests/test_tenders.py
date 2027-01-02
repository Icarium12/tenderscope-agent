"""Checks that need no API keys, database or network."""
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
import requests

sys.path.insert(0, str(Path(__file__).parent.parent))

import telegram_post
from pipeline import cross_check
from portal import parse_notice

ITEM = {
    "dosReference": "T_DT_1",
    "dosDatePublication": "2026-12-31",
    "dosDateLimiteDepot": "2027-02-23",
    "dosHeurelimitedepot": "10:00:00",
    "dosFichier": "https://example.org/pj/Avis marché n°1.pdf",
    "appelsoffres": {"apoObjet": "Travaux  de\nréseau", "typemarche": {"libelle": "Travaux"}},
    "autoriteContractante": {"denomination": "SBEE "},
}


def tender(**changes):
    row = {
        "ref": "T_DT_1", "title": "Travaux <urgent> & réseau", "buyer": "SBEE",
        "category": "Travaux", "deadline": date(2027, 2, 23), "deadline_time": "10:00",
        "budget": None, "requirements": ["Registre de commerce"],
        "pdf_url": "https://example.org/a.pdf",
    }
    return row | changes


def test_parse_notice_cleans_text_and_link():
    notice = parse_notice(ITEM)
    assert notice.title == "Travaux de réseau"
    assert notice.buyer == "SBEE"
    assert notice.deadline == date(2027, 2, 23)
    assert notice.deadline_time == "10:00"
    assert " " not in notice.pdf_url and notice.pdf_url.startswith("https://example.org/pj/")


def test_conflicting_deadline_is_flagged():
    notice = parse_notice(ITEM)
    same = SimpleNamespace(deadline=date(2027, 2, 23))
    other = SimpleNamespace(deadline=date(2027, 3, 1))
    assert cross_check(notice, same, []) == []
    assert len(cross_check(notice, other, ["no requirements"])) == 2


def test_portal_covers_a_deadline_missing_from_the_document():
    unread = SimpleNamespace(deadline=None)
    assert cross_check(parse_notice(ITEM), unread, ["no deadline"]) == []


def test_post_escapes_html_and_shows_deadline():
    text = telegram_post.format_post(tender())
    assert "Travaux &lt;urgent&gt; &amp; réseau" in text
    assert "23/02/2027 à 10h00" in text
    assert "Budget" not in text


def test_long_post_fits_telegram_limit():
    text = telegram_post.format_post(tender(title="x" * 900, requirements=["y" * 900] * 20))
    assert len(text) < 4096
    assert "et 14 autres conditions" in text


def test_send_never_reveals_the_token(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "secret-token")
    monkeypatch.setenv("TELEGRAM_CHANNEL", "@test")

    def fail(url, **_):
        raise requests.ConnectionError(f"cannot open {url}")

    monkeypatch.setattr(telegram_post.requests, "post", fail)
    with pytest.raises(RuntimeError) as error:
        telegram_post.send("hello")
    assert "secret-token" not in str(error.value)
