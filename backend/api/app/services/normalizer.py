from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

# Tracking parameters dropped before hashing/lookup. We don't want session tokens
# or campaign IDs leaking to upstream providers and we want different tracker-tagged
# URLs of the same page to share a cache entry.
TRACKING_PARAMS = frozenset({
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "fbclid", "gclid", "dclid", "msclkid",
    "mc_cid", "mc_eid", "_ga", "_gl",
    "yclid", "icid", "trk", "ref", "ref_src",
})


def normalize_url(raw: str) -> str:
    """Normalize a URL for cache hashing and reputation lookup.

    Lowercases scheme/host, drops fragment, removes well-known tracking query
    params, sorts remaining params for deterministic hashing.
    """
    parsed = urlparse(raw.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("URL must use http or https")
    if not parsed.netloc:
        raise ValueError("URL must include a host")

    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()

    kept = sorted(
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=False)
        if k.lower() not in TRACKING_PARAMS
    )
    query = urlencode(kept)
    path = parsed.path or "/"

    return urlunparse((scheme, netloc, path, parsed.params, query, ""))
