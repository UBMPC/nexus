import sys


# Change this assertion only alongside an approved Python-baseline upgrade.
def test_ci_uses_supported_python_minor() -> None:
    assert sys.version_info[:2] == (3, 13)
