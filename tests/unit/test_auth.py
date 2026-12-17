from nexus.core.auth import issue_session, verify_session


def test_signed_session_is_valid_until_expiry() -> None:
    token = issue_session("a-test-secret-with-sufficient-entropy", 2_000)

    assert verify_session("a-test-secret-with-sufficient-entropy", token, now=1_999)
    assert not verify_session("a-test-secret-with-sufficient-entropy", token, now=2_000)


def test_session_rejects_wrong_secret_and_tampering() -> None:
    token = issue_session("a-test-secret-with-sufficient-entropy", 2_000)

    assert not verify_session("a-different-secret-with-sufficient-entropy", token, now=1_999)
    assert not verify_session("a-test-secret-with-sufficient-entropy", f"{token}x", now=1_999)


def test_session_rejects_missing_and_malformed_tokens() -> None:
    assert not verify_session("secret", None, now=1_000)
    assert not verify_session("secret", "not-a-session", now=1_000)
