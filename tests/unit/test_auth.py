from nexus.core.auth import issue_session, verify_session


def test_signed_session_is_valid_until_expiry() -> None:
    token = issue_session("a" * 40, 2_000)

    assert verify_session("a" * 40, token, now=1_999)
    assert not verify_session("a" * 40, token, now=2_000)


def test_session_rejects_tampering_and_wrong_secret() -> None:
    token = issue_session("a" * 40, 2_000)

    assert not verify_session("b" * 40, token, now=1_999)
    assert not verify_session("a" * 40, token + "x", now=1_999)
    assert not verify_session("a" * 40, "not-a-session", now=1_999)
    assert not verify_session("a" * 40, None, now=1_999)
