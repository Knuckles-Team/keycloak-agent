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
from keycloak_agent.api.api_client_users import Api as UsersApi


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


def _users_api() -> UsersApi:
    """Build a users Api without running ApiClientBase.__init__ (no network)."""
    return object.__new__(UsersApi)


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2")
def test_reset_password_without_confirmation_refuses():
    credential = _credential_shaped()
    api = _users_api()
    api.request = MagicMock()
    out = api.reset_password("homelab", "user-1", credential)
    api.request.assert_not_called()
    assert out["error"] == "confirmation_required"
    assert credential not in json.dumps(out)


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2")
def test_reset_password_with_confirmation_resets():
    credential = _credential_shaped()
    api = _users_api()
    api.request = MagicMock(return_value={"status": "success"})
    out = api.reset_password("homelab", "user-1", credential, confirm=True)
    api.request.assert_called_once_with(
        "PUT",
        "/admin/realms/homelab/users/user-1/reset-password",
        data={"type": "password", "value": credential, "temporary": False},
    )
    assert credential not in json.dumps(out)


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2")
def test_reset_password_error_path_carries_no_password_material():
    credential = _credential_shaped()
    api = _users_api()
    api.base_url = "https://id.example"
    api._token_provider = None
    response = MagicMock()
    response.status_code = 400
    response.text = ""
    api._session = MagicMock()
    api._session.request.return_value = response
    with pytest.raises(Exception) as excinfo:
        api.reset_password("homelab", "user-1", credential, confirm=True)
    message = str(excinfo.value)
    assert credential not in message
    assert "400" in message
