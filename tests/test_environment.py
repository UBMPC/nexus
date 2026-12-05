import sys


def test_ci_uses_supported_python_minor() -> None:
    assert sys.version_info[:2] == (3, 13)
