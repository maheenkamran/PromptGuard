from proxy.redact import redact

def test_redacts():
    t, f = redact("key sk-test1234567890abcdefghij mail a.b@example.com")
    assert "sk-test" not in t and "example.com" not in t and "api_key" in f and "email" in f

def test_plain_text_untouched():
    t, f = redact("Hello there, nice weather today.")
    assert t == "Hello there, nice weather today." and f == []
