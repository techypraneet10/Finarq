"""Outbound network & SSRF security controls for MCP connectors (Phase 3.15)."""

import ipaddress
import socket
from urllib.parse import urlparse

from financial_rag.domain.exceptions import AuthorizationError, ValidationError

DEFAULT_ALLOWED_HOSTS: frozenset[str] = frozenset({"data.sec.gov", "www.sec.gov", "efts.sec.gov"})


def validate_outbound_url(
    url: str,
    allowed_hosts: frozenset[str] = DEFAULT_ALLOWED_HOSTS,
    require_https: bool = True,
) -> str:
    """Validate destination URL against host allowlist, HTTPS requirement, and private/loopback IP blocks."""
    parsed = urlparse(url)
    if require_https and parsed.scheme != "https":
        raise ValidationError(message=f"Only HTTPS destinations are permitted (got '{parsed.scheme}').")
    host = (parsed.hostname or "").lower().strip()
    if not host:
        raise ValidationError(message="Destination URL must contain a valid hostname.")
    if host not in allowed_hosts:
        raise AuthorizationError(message=f"Outbound host '{host}' is not in the approved allowlist.")

    # Block literal IP / loopback / private / link-local / cloud metadata addresses
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
            raise AuthorizationError(message=f"Destination IP '{host}' is in a restricted network range.")
    except ValueError:
        # Hostname: resolve and verify none of the resolved IPs are private/loopback/link-local
        try:
            infos = socket.getaddrinfo(host, None)
            for info in infos:
                addr_str = str(info[4][0])
                resolved_ip = ipaddress.ip_address(addr_str)
                if (
                    resolved_ip.is_private
                    or resolved_ip.is_loopback
                    or resolved_ip.is_link_local
                    or resolved_ip.is_reserved
                ):
                    raise AuthorizationError(
                        message=f"Resolved IP for '{host}' is in a restricted network range."
                    )
        except socket.gaierror:
            pass

    return url
