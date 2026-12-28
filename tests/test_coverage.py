from sentinelaid.coverage import NAMES, load, main, paragraph


def test_table_loads_with_every_indicator():
    t = load()
    assert len(t) > 10 and all(set(r) == set(NAMES) for r in t.values())


def test_paragraph_splits_full_partial_and_none():
    t = {"XYZ": {k: v for k, v in zip(NAMES, [1.0, 0.47, 0.0, 0.98, 1.0, 0.0, 0.5])}}
    p = paragraph("xyz", t)
    assert "most districts: conflict events, rainfall hazards, humanitarian needs" in p
    assert "market food prices (47% of districts)" in p and "who is working where (3W) (50% of districts)" in p
    assert "No district-level data: food security (IPC), displacement (IDPs)" in p
    assert "not evidence that the district is calm" in p


def test_unknown_country_is_never_reported_as_covered():
    p = paragraph("AFG", {})
    assert "cannot be stated" in p and "unsupported" in p


def test_cli_on_real_table(capsys):
    text = main(["BDI"])
    assert text.startswith("Evidence coverage for BDI")
