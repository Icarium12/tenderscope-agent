"""Preview tender posts, or publish them to a Telegram channel with --send."""
import argparse
import os
import sys
import time
from html import escape

import requests

import db

MAX_ITEMS = 6


def shorten(text: str, size: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= size else text[:size - 1].rstrip() + "…"


def format_post(tender: dict) -> str:
    hour = tender["deadline_time"].replace(":", "h")
    deadline = tender["deadline"].strftime("%d/%m/%Y") + (f" à {hour}" if hour else "")
    lines = [
        f"📢 <b>{escape(shorten(tender['title'], 300))}</b>",
        "",
        f"🏛 {escape(tender['buyer'])}",
        f"📅 Date limite : <b>{deadline}</b>",
        f"🏷 {escape(tender['category'])} · Réf. {escape(tender['ref'])}",
    ]
    if tender["budget"]:
        lines.append(f"💰 Budget : {escape(shorten(tender['budget'], 100))}")
    requirements = tender["requirements"]
    if requirements:
        lines += ["", "📋 <b>Conditions principales</b>"]
        lines += [f"• {escape(shorten(item, 220))}" for item in requirements[:MAX_ITEMS]]
        if len(requirements) > MAX_ITEMS:
            lines.append(f"… et {len(requirements) - MAX_ITEMS} autres conditions dans l'avis")
    lines += [
        "",
        f'🔗 <a href="{escape(tender["pdf_url"])}">Avis officiel (PDF)</a>',
        "<i>Résumé automatique. Vérifiez toujours l'avis officiel.</i>",
    ]
    return "\n".join(lines)


def send(text: str) -> None:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": os.environ["TELEGRAM_CHANNEL"], "text": text,
                  "parse_mode": "HTML", "link_preview_options": {"is_disabled": True}},
            timeout=30,
        )
        answer = response.json()
    except (requests.RequestException, ValueError) as error:
        # The address contains the token, so never show the original error.
        raise RuntimeError(f"Could not reach Telegram ({type(error).__name__})") from None
    if not answer.get("ok"):
        raise RuntimeError(f"Telegram refused the post: {answer.get('description')}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--send", action="store_true", help="publish instead of previewing")
    parser.add_argument("--limit", type=int, default=5, help="most tenders to post (default 5)")
    args = parser.parse_args()

    tenders = db.unposted(args.limit)
    if not tenders:
        print("Nothing new to post.")
    for tender in tenders:
        text = format_post(tender)
        if args.send:
            send(text)
            db.mark_posted(tender["ref"])
            print("posted", tender["ref"])
            time.sleep(3)  # Telegram limits how fast a bot can post
        else:
            print(text, "\n" + "-" * 60)


if __name__ == "__main__":
    main()
