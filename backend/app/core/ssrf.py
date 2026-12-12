import ipaddress
import socket
from urllib.parse import urlparse


class SSRFError(ValueError):
    pass


BLOCKED_HOSTS = {
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    "::1",
    "metadata.google.internal",
    "169.254.169.254",
}


def validate_safe_url(url: str) -> str:
    """Validate that a user-supplied URL is safe to fetch (no SSRF to internal networks)."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https"):
        raise SSRFError("Only http and https URLs are allowed.")
    if not parsed.hostname:
        raise SSRFError("URL must include a valid hostname.")

    hostname = parsed.hostname.lower()
    if hostname in BLOCKED_HOSTS or hostname.endswith(".local") or hostname.endswith(".internal"):
        raise SSRFError(f"Host '{hostname}' is blocked for security reasons.")

    try:
        addr_infos = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
    except socket.gaierror as exc:
        raise SSRFError(f"Unable to resolve hostname '{hostname}'.") from exc

    for info in addr_infos:
        ip_str = info[4][0]
        ip_obj = ipaddress.ip_address(ip_str)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        ):
            raise SSRFError(f"Resolved IP '{ip_str}' is in a restricted network range.")

    return url.strip()
