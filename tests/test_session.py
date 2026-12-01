from proxy import session

def test_accumulates_then_blocks():
    session.reset()
    over = False
    for _ in range(8):
        _, over = session.update("s1", 0.4)
    assert over

def test_benign_never_blocks():
    session.reset()
    for _ in range(50):
        _, over = session.update("s2", 0.0)
        assert not over

def test_decay_prevents_old_buildup():
    session.reset()
    for _ in range(3):
        session.update("s3", 0.4)
    for _ in range(10):
        session.update("s3", 0.0)
    assert session.get("s3")["score"] < 0.1
