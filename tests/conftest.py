"""pytest configuration: clear invalid SSL env vars set by the local system."""

import os


def pytest_configure(config: object) -> None:
    # The host machine has SSL_CERT_FILE / SSL_CERT_DIR / CURL_CA_BUNDLE pointing
    # to non-existent paths (zerobrew prefix).  Unset them so the requests library
    # falls back to its own bundled CA certificate store.
    for var in ("SSL_CERT_FILE", "SSL_CERT_DIR", "CURL_CA_BUNDLE"):
        os.environ.pop(var, None)
