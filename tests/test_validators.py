"""Unit tests for utils.validators."""

from utils.validators import validate_target


def test_valid_bare_domain():
    result = validate_target("example.com")
    assert result.is_valid
    assert result.hostname == "example.com"
    assert result.normalized_target == "https://example.com"


def test_valid_full_url():
    result = validate_target("https://example.com/some/path?x=1")
    assert result.is_valid
    assert result.hostname == "example.com"


def test_empty_input_rejected():
    result = validate_target("")
    assert not result.is_valid
    assert result.error is not None


def test_whitespace_only_rejected():
    result = validate_target("   ")
    assert not result.is_valid


def test_localhost_rejected():
    result = validate_target("localhost")
    assert not result.is_valid


def test_loopback_ip_rejected():
    result = validate_target("127.0.0.1")
    assert not result.is_valid


def test_private_ip_rejected():
    result = validate_target("192.168.1.10")
    assert not result.is_valid


def test_public_ip_accepted():
    result = validate_target("8.8.8.8")
    assert result.is_valid
    assert result.hostname == "8.8.8.8"


def test_malformed_domain_rejected():
    result = validate_target("not a domain!!")
    assert not result.is_valid


def test_domain_with_port():
    result = validate_target("https://example.com:8443")
    assert result.is_valid
    assert "8443" in result.normalized_target
