"""Send a first-login or password-reset link (row R012).

The identity provider creates and sends the link; the reply holds sent,
the actions and the expiry only, and no link, token or password reaches
the caller. A realm without a mail transport is refused. Mocked HTTP at
the Api.request boundary over an in-memory store: no network, no real
person, no real hostname.
"""

import pytest
from scion_sdk.exceptions import RefusalError

from keycloak_agent.api.api_client_users import Api
from keycloak_agent.mcp import _guard

PERSON_ONE = {
    "id": "user-1",
    "username": "person-one",
    "email": "person-one@example.test",
    "firstName": "Person",
    "lastName": "One",
    "enabled": True,
}
PERSON_TWO = {
    "id": "user-2",
    "username": "person-two",
    "email": "",
    "firstName": "Person",
    "lastName": "Two",
    "enabled": True,
}
APP_CLIENT = {
    "id": "client-1",
    "clientId": "app-client",
    "redirectUris": [
        "https://app.example.test/callback",
        "https://app.example.test/wildcard/*",
    ],
}


def _mail_api(monkeypatch):
    """A users Api over an in-memory store with a mail-transport flag."""
    monkeypatch.setenv("KEYCLOAK_REALM", "application")
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"application"}],
    )
    api = object.__new__(Api)
    calls: list = []
    state = {"mail": True}

    def request(method, endpoint, params=None, data=None):
        calls.append((method, endpoint, params, data))
        if endpoint == "/admin/realms/application/users/user-1":
            if method != "GET":
                raise AssertionError(f"unexpected request: {method} {endpoint}")
            return dict(PERSON_ONE)
        if endpoint == "/admin/realms/application/users/user-2":
            if method != "GET":
                raise AssertionError(f"unexpected request: {method} {endpoint}")
            return dict(PERSON_TWO)
        if endpoint == "/admin/realms/application/users/user-9":
            raise Exception("API error: 404")
        if endpoint == "/admin/realms/application/clients":
            wanted = str((params or {}).get("clientId") or "")
            return [dict(APP_CLIENT)] if wanted == "app-client" else []
        if endpoint == "/admin/realms/application/users/user-1/execute-actions-email":
            if method != "PUT":
                raise AssertionError(f"unexpected request: {method} {endpoint}")
            if not state["mail"]:
                raise Exception("API error: 400")
            return {"status": "success"}
        raise AssertionError(f"unexpected request: {method} {endpoint}")

    monkeypatch.setattr(api, "request", request)
    return api, calls, state


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
def test_no_link_is_returned_and_missing_mail_transport_is_refused(monkeypatch):
    api, calls, state = _mail_api(monkeypatch)
    sent = api.send_actions_email("user-1", ["UPDATE_PASSWORD"], confirm=True)
    assert sent["sent"] is True
    assert set(sent) == {"sent", "actions", "expiry"}
    assert sent["actions"] == ["UPDATE_PASSWORD"]
    # The realm without a mail transport refuses and sends nothing.
    state["mail"] = False
    with pytest.raises(RefusalError) as refused:
        api.send_actions_email("user-1", ["UPDATE_PASSWORD"], confirm=True)
    assert refused.value.reason == "MAIL_TRANSPORT_UNCONFIGURED"
    assert "link" not in str(sent).lower()
    assert "token" not in str(sent).lower()


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
def test_the_lifespan_is_capped_by_the_setting(monkeypatch):
    monkeypatch.setenv("KEYCLOAK_EMAIL_ACTIONS_LIFESPAN", "60")
    api, calls, _ = _mail_api(monkeypatch)
    sent = api.send_actions_email(
        "user-1", ["UPDATE_PASSWORD"], lifespan=3600, confirm=True
    )
    assert sent["expiry"] == 60
    puts = [call for call in calls if call[0] == "PUT"]
    assert puts[0][2]["lifespan"] == 60


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
def test_an_action_outside_the_allowed_set_is_refused(monkeypatch):
    monkeypatch.setenv("KEYCLOAK_EMAIL_ACTIONS_ALLOWED", "UPDATE_PASSWORD")
    api, calls, _ = _mail_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        api.send_actions_email("user-1", ["VERIFY_EMAIL"], confirm=True)
    assert refused.value.reason == "ACTION_NOT_ALLOWED"
    with pytest.raises(RefusalError) as refused:
        api.send_actions_email("user-1", [], confirm=True)
    assert refused.value.reason == "ACTION_NOT_ALLOWED"
    assert [call for call in calls if call[0] == "PUT"] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
def test_an_unregistered_redirect_is_refused(monkeypatch):
    api, calls, _ = _mail_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        api.send_actions_email(
            "user-1",
            ["UPDATE_PASSWORD"],
            client_id="app-client",
            redirect_uri="https://other.example.test/callback",
            confirm=True,
        )
    assert refused.value.reason == "REDIRECT_NOT_REGISTERED"
    with pytest.raises(RefusalError) as refused:
        api.send_actions_email(
            "user-1",
            ["UPDATE_PASSWORD"],
            redirect_uri="https://app.example.test/callback",
            confirm=True,
        )
    assert refused.value.reason == "REDIRECT_NOT_REGISTERED"
    assert [call for call in calls if call[0] == "PUT"] == []
    # A registered redirect of the named client goes through.
    sent = api.send_actions_email(
        "user-1",
        ["UPDATE_PASSWORD"],
        client_id="app-client",
        redirect_uri="https://app.example.test/callback",
        confirm=True,
    )
    assert sent["sent"] is True
    puts = [call for call in calls if call[0] == "PUT"]
    assert puts[-1][2]["redirect_uri"] == "https://app.example.test/callback"
    assert puts[-1][2]["client_id"] == "app-client"


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
def test_a_user_without_an_email_is_refused(monkeypatch):
    api, calls, _ = _mail_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        api.send_actions_email("user-2", ["UPDATE_PASSWORD"], confirm=True)
    assert refused.value.reason == "USER_HAS_NO_EMAIL"
    assert [call for call in calls if call[0] == "PUT"] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
def test_an_unknown_user_is_refused(monkeypatch):
    api, calls, _ = _mail_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        api.send_actions_email("user-9", ["UPDATE_PASSWORD"], confirm=True)
    assert refused.value.reason == "USER_NOT_FOUND"
    assert [call for call in calls if call[0] == "PUT"] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
def test_an_unapproved_send_sends_nothing(monkeypatch):
    api, calls, _ = _mail_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        api.send_actions_email("user-1", ["UPDATE_PASSWORD"])
    assert refused.value.reason == "WRITE_NOT_APPROVED"
    assert calls == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
def test_the_master_realm_is_refused_before_any_request(monkeypatch):
    api, calls, _ = _mail_api(monkeypatch)
    monkeypatch.setenv("KEYCLOAK_REALM", "master")
    # Even a realm the catalog entitles is refused while it is the master realm.
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"master"}],
    )
    with pytest.raises(RefusalError) as refused:
        api.send_actions_email("user-1", ["UPDATE_PASSWORD"], confirm=True)
    assert refused.value.reason == "REALM_NOT_ALLOWED"
    assert calls == []
