import pytest

from app.services.normalizer import normalize_url


def test_strips_tracking_params():
    raw = "https://example.com/path?utm_source=twitter&q=keep&fbclid=abc"
    assert normalize_url(raw) == "https://example.com/path?q=keep"


def test_lowercases_scheme_and_host():
    assert normalize_url("HTTPS://Example.COM/Path") == "https://example.com/Path"


def test_strips_fragment():
    assert normalize_url("https://example.com/page#section") == "https://example.com/page"


def test_sorts_remaining_params():
    assert normalize_url("https://example.com/?b=2&a=1") == "https://example.com/?a=1&b=2"


def test_adds_root_path():
    assert normalize_url("https://example.com") == "https://example.com/"


def test_rejects_non_http():
    with pytest.raises(ValueError):
        normalize_url("ftp://example.com/file")


def test_rejects_no_host():
    with pytest.raises(ValueError):
        normalize_url("/just/a/path")


def test_two_tracking_only_urls_collide():
    """Same page with different trackers should hash to the same cache key."""
    a = normalize_url("https://example.com/x?utm_source=a&fbclid=1")
    b = normalize_url("https://example.com/x?utm_source=b&gclid=2")
    assert a == b == "https://example.com/x"
