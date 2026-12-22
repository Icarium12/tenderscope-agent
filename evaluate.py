import time 
import unicodedata

from cases import CASES
from extract import extract_tender


def norm(value):
    text = unicodedata.normalize("NFKD", str(value or "")).lower()
    return "".join(c for c in text if not unicodedata.combining(c))

def digits(value):
    return "".join(c for c in str(value or "") if c.isdigit())

def score(tender, exp):
    reqs = norm(" ".join(tender.requirements))
    buyer_text = norm(tender.buyer)
    if buyer_text == "who":
        buyer_text = norm("World Health Organization")
    buyer_ok = (tender.buyer is None) if exp["buyer"] is None else norm(exp["buyer"]) in buyer_text
    return {
        "buyer": buyer_ok,
        "country": norm(tender.country) == norm(exp["country"]),
        "deadline": str(tender.deadline or "") == (exp["deadline"] or ""),
        "budget": digits(tender.budget) == digits(exp["budget"]),
        "requirements": all(any(w in reqs for w in group) for group in exp["requirements"])
                        if exp["requirements"] else not tender.requirements,
    }

passed =  total = 0
for case in CASES:
    try:
        tender = extract_tender(case["text"])
        results = score(tender, case["expected"])
    except Exception as error:
        print(case["id"], "ERROR:", error)
        total += 5
        continue

    failed = [name for name, ok in results.items() if not ok]
    print(case["id"], "failed:" if failed else "passed", failed or "")
    if failed:
        print(" got:", tender.model_dump())
    passed += sum(results.values())
    total+= len(results)
    time.sleep(5) # stay under the tokens-per-minuter limit

print(f"Score: {passed}/{total}")