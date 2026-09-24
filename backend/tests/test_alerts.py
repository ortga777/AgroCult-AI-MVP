from app.services.alerts import fingerprint

def test_alert_fingerprint_is_stable():
    a = fingerprint("AO-1", "rain", "high", "Heavy rain")
    b = fingerprint("AO-1", "rain", "high", "Heavy rain")
    assert a == b
