from datetime import date

from sentinelaid import brief_tools as B
from sentinelaid.brief_cli import main

REPORTS = [
    {
        "source": "Agency A",
        "date": "2027-03-01",
        "url": "https://example.org/a",
        "text": "On 25 February 2027 heavy fighting forced 12,000 people to leave their homes and seek shelter in camps. "
        "Hospitals report 340 cholera cases this week. Contact press@example.org.",
    },
    {
        "source": "Newswire B",
        "date": "2027-03-02",
        "url": "https://example.org/b",
        "text": "On 25 February 2027 heavy fighting forced 12,000 people to leave their homes and seek shelter in camps, "
        "officials said.",
    },
    {
        "source": "NGO C",
        "date": "2027-03-03",
        "url": "",
        "text": "Local volunteers estimate 15,000 displaced people now live in tents near the river. Food rations are "
        "running out for 2,000 families.",
    },
    {
        "source": "Old blog",
        "date": "2027-03-03",
        "url": "",
        "text": "Photos from 3 April 2024 show 500 families sheltering in schools.",
    },
]


def test_claims_and_copies():
    cl = B.claims(REPORTS)
    assert any(c["value"] == 12000 and c["sector"] == "shelter" for c in cl)
    assert any(c["what"] == "cases" and c["sector"] == "health" for c in cl)
    assert all("press@" not in c["sentence"] for c in cl)
    assert B.copies(REPORTS) == {"Newswire B": "Agency A"}


def test_ranges_unknowns_stale_timeline():
    rg = B.figure_ranges(B.claims(REPORTS), REPORTS)
    shelter = next(r for r in rg if r["sector"] == "shelter" and r["figure"] in ("people", "displaced"))
    assert shelter["independent_sources"] >= 1
    people = [r for r in rg if r["figure"] == "people" and r["sector"] == "shelter"][0]
    assert people["reports"] == 2 and people["independent_sources"] == 1 and people["confidence"] == "single source"
    un = B.unknowns(rg)
    assert any("education" in u for u in un) and any("rests on one source" in u for u in un)
    st = B.stale(REPORTS, date(2027, 3, 5))
    assert any("2024-04-03" in s for s in st)
    assert B.timeline(REPORTS)[0]["date"] == "2024-04-03"


def test_brief_and_cli(tmp_path):
    md = B.brief(REPORTS, today=date(2027, 3, 5))
    assert "| Independent sources |" in md and "## Not known" in md and "researcher's decision" in md
    import json

    f = tmp_path / "r.json"
    f.write_text(json.dumps(REPORTS))
    assert main([str(f), "--out", str(tmp_path / "o")]) == 0 and (tmp_path / "o" / "brief.md").exists()


def test_documents_needs_pdf(tmp_path):
    d = tmp_path / "docs"
    d.mkdir()
    (d / "a.html").write_text("<html><script>x()</script><p>Water points closed; 3,000 people need clean water.</p>")
    (d / "b.txt").write_text("Clinics report 120 cholera cases among displaced families.")
    r = B.read_document(d / "a.html")
    assert "x()" not in r["text"] and "3,000 people" in r["text"]
    assert B.needs_summary(REPORTS)["health"] == 1
    assert main([str(d), "--pdf", "--docx", "--out", str(tmp_path / "o")]) == 0
    assert (tmp_path / "o" / "brief.pdf").stat().st_size > 500 and (tmp_path / "o" / "brief.docx").exists()
