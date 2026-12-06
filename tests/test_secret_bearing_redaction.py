"""Secret-bearing redaction of the keycloak tool surface.

R002.1: client-secret outputs and client representations are redacted by
default. R002.2: password reset refuses without an explicit confirmation and
no error carries password material. Every fixture builds a credential-shaped
string at run time; no test holds a secret value.
"""

from __future__ import annotations

import json
import secrets
from unittest.mock import MagicMock

import pytest
from scion_sdk.mcp.secret_redaction import REDACTED

from keycloak_agent.api.api_client_clients import Api as ClientsApi


def _credential_shaped() -> str:
    """A credential-shaped string built at run time, never a fixed value."""
    return "kc_secret_" + secrets.token_urlsafe(24)


def _clients_api(reply) -> ClientsApi:
    """Build a clients Api without running ApiClientBase.__init__ (no network)."""
    api = object.__new__(ClientsApi)
    api.request = MagicMock(return_value=reply)
    return api


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1")
def test_get_client_secret_output_is_redacted_by_default():
    credential = _credential_shaped()
    api = _clients_api({"type": "secret", "value": credential})
    out = api.get_client_secret("homelab", "uuid-1")
    assert credential not in json.dumps(out)
    assert out["client_secret"] == REDACTED


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1")
def test_regenerate_client_secret_output_is_redacted_by_default():
    credential = _credential_shaped()
    api = _clients_api({"type": "secret", "value": credential})
    out = api.regenerate_client_secret("homelab", "uuid-1")
    assert credential not in json.dumps(out)
    assert out["client_secret"] == REDACTED


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1")
def test_regenerate_by_client_id_output_is_redacted_by_default():
    credential = _credential_shaped()
    api = object.__new__(ClientsApi)
    api.find_client_by_client_id = MagicMock(return_value={"id": "uuid-9"})
    api.request = MagicMock(return_value={"type": "secret", "value": credential})
    out = api.regenerate_client_secret_by_client_id("homelab", "svc")
    assert credential not in json.dumps(out)
    assert out["client_secret"] == REDACTED
    assert out["client_uuid"] == "uuid-9"


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1")
def test_client_representation_masks_secret_shaped_fields():
    credential = _credential_shaped()
    api = _clients_api(
        {
            "id": "uuid-1",
            "clientId": "svc",
            "secret": credential,
            "clientSecret": credential,
        }
    )
    out = api.get_client("homelab", "uuid-1")
    dumped = json.dumps(out)
    assert credential not in dumped
    assert out["secret"] == REDACTED
    assert out["clientSecret"] == REDACTED
    assert out["clientId"] == "svc"
