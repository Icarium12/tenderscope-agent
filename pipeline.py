"""Find new tenders, read and extract them, check the result and save it."""
import argparse

from groq import RateLimitError

import db
import portal


def cross_check(notice, tender, problems: list[str]) -> list[str]:
    """Compare what the model read with the portal's own record."""
    # The portal supplies the deadline, so one missing from the document is fine.
    problems = [p for p in problems if p != "no deadline"]
    if tender.deadline and tender.deadline != notice.deadline:
        problems.append(f"document says {tender.deadline}, portal says {notice.deadline}")
    return problems


def process(notice) -> tuple[str, list[str]]:
    from graph import graph
    from ocr import read_pdf
    from rag_extract import select_context

    text = select_context(read_pdf(portal.download(notice)))
    result = graph.invoke(
        {"text": text, "tender": None, "problems": [], "attempts": 0, "status": ""}
    )
    problems = cross_check(notice, result["tender"], result["problems"])
    status = "needs_review" if problems else "ready"
    db.save_tender(notice, result["tender"], status, problems)
    return status, problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=5, help="most tenders to process (default 5)")
    args = parser.parse_args()

    notices = portal.open_notices()
    known = db.known_refs()
    new = [n for n in notices if n.ref not in known]
    print(f"{len(notices)} open tenders, {len(new)} new")
    for notice in new[:args.limit]:
        print(f"{notice.ref}: {notice.title[:80]}", flush=True)
        try:
            status, problems = process(notice)
            print(" ", status, "; ".join(problems), flush=True)
        except RateLimitError as error:
            print("  Groq limit reached, stopping here:", error, flush=True)
            break
        except Exception as error:  # not saved, so the next run tries it again
            print("  FAILED:", error, flush=True)


if __name__ == "__main__":
    main()
