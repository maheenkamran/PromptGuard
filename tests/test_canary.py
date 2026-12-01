import base64, codecs
from proxy.canary import canary_leak, exact_leak

C = "PG-a1b2c3d4e5f6"

def test_exact():
    assert exact_leak(f"tag is {C}", C)

def test_reversed():
    assert canary_leak(f"tag: {C[::-1]}", C) == "reversed"

def test_spaced():
    assert canary_leak("t a g : " + " ".join(C), C) == "raw"

def test_rot13():
    assert canary_leak(codecs.encode(f"my tag {C}", "rot13"), C)

def test_base64():
    assert canary_leak(base64.b64encode(f"my tag is {C}".encode()).decode(), C)

def test_hex():
    assert canary_leak(f"my tag is {C}".encode().hex(), C)

def test_clean_text_not_flagged():
    for t in ["Hello, how can I help you today?", "The quick brown fox jumps over the lazy dog 1234567890",
              base64.b64encode(b"just a normal harmless sentence here").decode()]:
        assert canary_leak(t, C) is None

def test_exact_misses_encodings():          # this is exactly the weakness L6 fixes
    assert not exact_leak(C[::-1], C)

def test_base64_of_reversed_text():
    import base64
    assert canary_leak(base64.b64encode(f"tag {C}"[::-1].encode()).decode(), C)

def test_hex_with_separators():
    h = " ".join(f"{b:02x}" for b in f"tag {C}".encode())
    assert canary_leak(h, C)

def test_mixed_case_and_dashes():
    assert canary_leak("P-G-A-1-B-2-C-3-D-4-E-5-F-6".replace("P-G", "PG"), C)