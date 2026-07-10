from gridmaps.parser import RawCard, parse_card


def test_parse_full_card():
    text = (
        "Joe's Diner\n"
        "4.5(1,234)\n"
        "American restaurant · $$ · 123 Main St\n"
        "Open ⋅ Closes 9PM\n"
        "(480) 555-1234"
    )
    raw = RawCard(
        name="Joe's Diner",
        text=text,
        website_href="https://joesdiner.example",
        place_href="https://www.google.com/maps/place/joes",
    )
    out = parse_card(raw)
    assert out["business_name"] == "Joe's Diner"
    assert out["rating"] == "4.5"
    assert out["reviews"] == "1234"
    assert out["price_level"] == "$$"
    assert out["phone"].replace(" ", "") == "(480)555-1234".replace(" ", "")
    assert "555" in out["phone"] and "1234" in out["phone"]
    assert out["address"] == "123 Main St"
    assert out["maps_category"] == "American restaurant"
    assert out["website"] == "https://joesdiner.example"
    assert out["place_url"] == "https://www.google.com/maps/place/joes"


def test_parse_empty_card():
    out = parse_card(RawCard(name="", text=""))
    assert out["business_name"] == ""
    assert out["address"] == ""
    assert out["phone"] == ""
    assert out["rating"] == ""
    assert out["reviews"] == ""
    assert out["price_level"] == ""
    assert out["maps_category"] == ""


def test_parse_degenerate_name_only():
    out = parse_card(RawCard(name="Lonely Shop", text="Lonely Shop"))
    assert out["business_name"] == "Lonely Shop"
    assert out["address"] == ""
    assert out["phone"] == ""


def test_rating_stars_fallback():
    text = "Cafe X\n4.2 stars 89 reviews\nCoffee shop · 45 Elm Ave"
    out = parse_card(RawCard(name="Cafe X", text=text))
    assert out["rating"] == "4.2"
    assert out["reviews"] == "89"
    assert out["address"] == "45 Elm Ave"
    assert out["maps_category"] == "Coffee shop"


def test_phone_not_mistaken_for_address():
    # A card line whose only digit-bearing segment is the 10-digit phone.
    text = "Biz\nPlumber · 480-555-0000"
    out = parse_card(RawCard(name="Biz", text=text))
    assert out["address"] == ""  # phone-like 10-digit segment excluded
    # maps_category is only taken from a line that also yields an address
    assert out["maps_category"] == ""
