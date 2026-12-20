from qrforge import payloads as p
from qrforge.cli import _coerce


def test_url_adds_scheme():
    assert p.url("example.com") == "https://example.com"
    assert p.url("http://a.b") == "http://a.b"


def test_wifi():
    assert p.wifi("Casa", "abc") == "WIFI:T:WPA;S:Casa;P:abc;;"
    assert p.wifi("Abierta") == "WIFI:T:nopass;S:Abierta;;"
    assert p.wifi("a;b", "c:d") == "WIFI:T:WPA;S:a\\;b;P:c\\:d;;"


def test_email_sms_phone_geo():
    assert p.email("a@b.com", "Hola mundo") == "mailto:a@b.com?subject=Hola%20mundo"
    assert p.sms("123", "hi") == "SMSTO:123:hi"
    assert p.phone("+54 11") == "tel:+54 11"
    assert p.geo(-34.6, -58.4) == "geo:-34.6,-58.4"


def test_geo_range():
    try:
        p.geo(100, 0)
    except ValueError:
        return
    raise AssertionError("debió fallar")


def test_whatsapp():
    assert p.whatsapp("+54 9 11 2233-4455", "hola") == "https://wa.me/5491122334455?text=hola"


def test_vcard():
    v = p.vcard("Ana Pérez", phone_number="123", mail="a@b.c")
    assert v.startswith("BEGIN:VCARD") and "FN:Ana Pérez" in v and "N:Pérez;Ana;;;" in v
    assert "TEL:123" in v and v.endswith("END:VCARD")


def test_event():
    e = p.event("Asado", "2026-12-31T21:00")
    assert "DTSTART:20261231T210000" in e and "DTEND:20261231T210000" in e


def test_otp_and_crypto():
    assert p.otp("abcd efgh", "ana@x.com", "Miapp") == \
        "otpauth://totp/Miapp:ana@x.com?secret=ABCDEFGH&issuer=Miapp"
    assert p.crypto("bc1xyz", amount=0.5) == "bitcoin:bc1xyz?amount=0.5"


def test_coerce_types():
    assert _coerce(p.geo, {"lat": "-34.6", "lon": "-58.4"}) == {"lat": -34.6, "lon": -58.4}
    assert _coerce(p.wifi, {"ssid": "X", "hidden": "si"}) == {"ssid": "X", "hidden": True}
