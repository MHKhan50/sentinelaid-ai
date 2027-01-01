from sentinelaid import brief_tools as B


def test_figures_in_other_languages_become_claims():
    reports = [
        {"source": "A", "text": "أسفر القصف عن مقتل ٢٣ شخصاً وإصابة ٤٥ جريحاً في المستشفى.", "date": "2026-08-01"},
        {"source": "B", "text": "سیلاب سے 12 ہزار افراد بے گھر ہو گئے۔ خیمے کم ہیں۔", "date": "2026-08-02"},
        {"source": "C", "text": "Depremde 1.250 kişi hayatını kaybetti.", "date": "2026-08-03"},
        {"source": "D", "text": "15 000 personnes déplacées en 2023.", "date": "2026-08-03"},
    ]
    got = {(c["source"], c["what"], c["value"]) for c in B.claims(reports)}
    assert {("A", "killed", 23.0), ("A", "injured", 45.0), ("B", "displaced", 12000.0), ("C", "killed", 1250.0),
            ("D", "displaced", 15000.0)} <= got
    a = [c for c in B.claims(reports) if c["source"] == "A"][0]
    assert a["sector"] == "health" and "٢٣" in a["sentence"]
