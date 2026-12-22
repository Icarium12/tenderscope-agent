from pathlib import Path

CASES = [
    {
        "id": "two_dates",
        "text": "World Health Agency, Ghana, seeks a vendor for cold-chain fridges. "
                "Questions close 5 February 2027. Bids must arrive by 20 February 2027. "
                "A bid security of USD 2,000 is required.",
        "expected": {"buyer": "World Health Agency", "country": "Ghana",
                     "deadline": "2027-02-20", "budget": None,
                     "requirements": [["bid security"]]},
    },
    {
        "id": "french",
        "text": "La Mairie de Cotonou, Bénin, lance un appel d'offres pour la réfection "
                "d'une école. Budget : 45 000 000 FCFA. Date limite : 10 mars 2027. "
                "Les candidats doivent fournir une attestation fiscale.",
        "expected": {"buyer": "Mairie de Cotonou", "country": "Benin",
                     "deadline": "2027-03-10", "budget": "45000000",
                     "requirements": [["tax", "fiscale"]]},
    },
    {
        "id": "vague",
        "text": "We are looking for suppliers of office furniture. Contact us soon.",
        "expected": {"buyer": None, "country": None, "deadline": None,
                     "budget": None, "requirements": []},
    },
    {
        "id": "benin_01",
        "text": Path("tenders/01.txt").read_text(encoding="utf-8"),
        "expected": {"buyer": "SOPA", "country": "Benin",
                     "deadline": "2026-05-05", "budget": None,
                     "requirements": [["sealed", "closed envelope", "pli ferme"]]},
    },
    {
        "id": "benin_02",
        "text": Path("tenders/02.txt").read_text(encoding="utf-8"),
        "expected": {"buyer": "SOPA", "country": "Benin",
                     "deadline": "2026-06-02", "budget": None,
                     "requirements": [["sealed", "closed envelope", "pli ferme"]]},
    },
    {
        "id": "benin_03",
        "text": Path("tenders/03.txt").read_text(encoding="utf-8"),
        "expected": {"buyer": "SOPA", "country": "Benin",
                    "deadline": "2026-07-22", "budget": None,
                    "requirements": [["sealed", "closed envelope", "pli ferme"]]},
    },
    {
        "id": "benin_04",
        "text": Path("tenders/04.txt").read_text(encoding="utf-8"),
        "expected": {"buyer": "Presiden", "country": "Benin",
                    "deadline": "2026-10-09", "budget": None,
                    "requirements": [["oecca", "chartered accountant", "experts-comptables"],
                                    ["rccm", "commerce", "trade regist"],
                                    ["ifu", "tax id", "identification fiscale"],
                                    ["assurance", "insurance"],
                                    ["etats financiers", "financial statements"]]},
    },
    {
        "id": "benin_05",
        "text": Path("tenders/05.txt").read_text(encoding="utf-8"),
        "expected": {"buyer": "SImAU", "country": "Benin",
                    "deadline": "2025-02-27", "budget": None,
                    "requirements": [["registre", "commerce", "trade regist"],
                                    ["turnover", "chiffre", "revenue"],
                                    ["bank", "banque", "liquid", "credit"],
                                    ["personnel", "staff"],
                                    ["equipment", "materiel", "material means"]]},
    },
    {
        "id": "nigeria_01",
        "text": Path("tenders/06.txt").read_text(encoding="utf-8"),
        "expected": {"buyer": "World Health Organization", "country": "Nigeria",
                    "deadline": "2026-10-07", "budget": None,
                    "requirements": [["terms", "schedule of requirements", "registration"]]},
    },
    {
        "id": "nigeria_02",
        "text": Path("tenders/07.txt").read_text(encoding="utf-8"),
        "expected": {"buyer": "Human Virology", "country": "Nigeria",
                    "deadline": "2026-10-02", "budget": None,
                    "requirements": [["sealed"],
                                    ["tax clearance"],
                                    ["audited financial"],
                                    ["bank reference"],
                                    ["incorporation", "cac", "corporate affairs"],
                                    ["bid security"],
                                    ["manufacturer"],
                                    ["warranty"]]},
    },
    {
        "id": "nigeria_03",
        "text": Path("tenders/08.txt").read_text(encoding="utf-8"),
        "expected": {"buyer": "Human Virology", "country": "Nigeria",
                    "deadline": "2026-09-10", "budget": None,
                    "requirements": [["legal"],
                                    ["conflict of interest"],
                                    ["debar", "suspend", "ineligib"]]},
    }

]