from sentinelaid import brief_tools as B


def test_mask_hides_locations_addresses_photos_and_names():
    B.PRIVATE_NAMES[:] = ["Amina Yusuf"]
    t = ("Amina Yusuf was seen at 31.5204, 74.3587 and at 12 Canal Road; grid 43R DN 1234 5678; "
         "photo IMG_2211.jpg posted, call +44 7700 900123")
    m = B.mask(t)
    for bad in ["Amina", "31.5204", "Canal Road", "IMG_2211", "7700"]:
        assert bad not in m
    assert "[exact location removed]" in m and "[address removed]" in m and "[photo removed]" in m and "[name]" in m
    B.PRIVATE_NAMES[:] = []


def test_mask_keeps_ordinary_numbers():
    assert B.mask("About 1,200 families reached in 3 districts on 4 May.") == "About 1,200 families reached in 3 districts on 4 May."


def test_dates_are_not_taken_for_phone_numbers():
    assert B.mask("report of 2026-08-02, call 0300 1234567") == "report of 2026-08-02, call [phone]"
