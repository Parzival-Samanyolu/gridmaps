from gridmaps.dedup import norm_key


def test_case_insensitive():
    assert norm_key("Joe's Diner", "Phoenix, AZ") == norm_key("joe's diner", "phoenix, az")


def test_accent_insensitive():
    assert norm_key("Café Olé", "Sao Paulo") == norm_key("Cafe Ole", "Sao Paulo")


def test_punctuation_stripped():
    assert norm_key("A.B.C. Plumbing, Inc.", "Mesa, AZ") == norm_key("ABC Plumbing Inc", "Mesa AZ")


def test_location_separates_key():
    # Same business name, different location -> different key.
    assert norm_key("Acme", "Phoenix, AZ") != norm_key("Acme", "Tucson, AZ")


def test_key_shape():
    k = norm_key("Joe's Diner", "Phoenix, AZ")
    assert "|" in k
    assert all(c.isalnum() or c == "|" for c in k)
    assert k.lower() == k
