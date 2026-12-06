"""Secret-bearing reply handling for the Keycloak admin API model layer.

The shared SDK redaction capability does the masking: ``REDACTED`` is the SDK
replacement marker and ``sanitize_tool_response`` redacts every secret-named
field. A client-secret reply names its secret field ``value``, which the
secret-name rule does not match, so the model layer moves it under the
secret-named field ``client_secret`` before the shared capability runs.
"""

from typing import Any

from scion_sdk.mcp.secret_redaction import REDACTED
from scion_sdk.privacy import sanitize_tool_response

__all__ = ["REDACTED", "redact_client_secret", "redact_representation"]


def redact_client_secret(payload: Any) -> Any:
    """A client-secret reply whose secret-bearing fields are redacted."""
    if isinstance(payload, dict):
        payload = dict(payload)
        secret = payload.pop("value", None)
        if secret not in (None, ""):
            payload["client_secret"] = secret
    return sanitize_tool_response(payload)


def redact_representation(payload: Any) -> Any:
    """A remote representation whose secret-named fields are redacted."""
    return sanitize_tool_response(payload)
