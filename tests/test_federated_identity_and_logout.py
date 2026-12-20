"""Federated identity links and ending sessions (row R013).

The link reply carries the provider alias and the external user name,
never a token; ending every session is the offboarding step that makes
a disabled account stop working at once, and with no session it is a
no-op returning ``ended: 0``. Mocked HTTP at the Api.request boundary
over an in-memory store: no network, no real person.
"""

import pytest
from scion_sdk.exceptions import RefusalError

from keycloak_agent.api.api_client_users import Api
from keycloak_agent.mcp import _guard

LINK = {
    "identityProvider": "example-idp",
    "userId": "ext-person-one",
    "userName": "person-one-external",
}


def _identity_api(monkeypatch, sessions):
    """A users Api over an in-memory store with a session list."""
    monkeypatch.setenv("KEYCLOAK_REALM", "application")
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"application"}],
    )
    api = object.__new__(Api)
    calls: list = []
    state = {"sessions": list(sessions)}

    def request(method, endpoint, params=None, data=None):
        calls.append((method, endpoint, params, data))
        if endpoint == "/admin/realms/application/users/user-1":
            if method != "GET":
                raise AssertionError(f"unexpected request: {method} {endpoint}")
            return {"id": "user-1", "username": "person-one"}
        if endpoint == "/admin/realms/application/users/user-9":
            raise Exception("API error: 404")
        if endpoint == "/admin/realms/application/users/user-1/federated-identity":
            if method != "GET":
                raise AssertionError(f"unexpected request: {method} {endpoint}")
            return [dict(LINK)]
        if endpoint == "/admin/realms/application/users/user-1/sessions":
            if method != "GET":
                raise AssertionError(f"unexpected request: {method} {endpoint}")
            return [dict(s) for s in state["sessions"]]
        if endpoint == "/admin/realms/application/users/user-1/logout":
            if method != "POST":
                raise AssertionError(f"unexpected request: {method} {endpoint}")
            state["sessions"] = []
            return {"status": "success"}
        raise AssertionError(f"unexpected request: {method} {endpoint}")

    monkeypatch.setattr(api, "request", request)
    return api, calls, state


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013
def test_logout_with_no_session_is_a_noop_and_links_carry_no_token(monkeypatch):
    api, calls, state = _identity_api(monkeypatch, [])
    links = api.list_federated_identities("user-1")
    assert links["identities"] == [
        {"provider": "example-idp", "userName": "person-one-external"}
    ]
    assert "token" not in str(links).lower()
    assert set(links["identities"][0]) == {"provider", "userName"}
    state["sessions"] = []
    result = api.logout_user("user-1", confirm=True)
    assert result["ended"] == 0
    assert [c for c in calls if c[0] == "POST"] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013
def test_logout_ends_every_session(monkeypatch):
    api, calls, state = _identity_api(
        monkeypatch, [{"id": "s-1"}, {"id": "s-2"}, {"id": "s-3"}]
    )
    result = api.logout_user("user-1", confirm=True)
    assert result["ended"] == 3
    assert len([c for c in calls if c[0] == "POST"]) == 1
    assert state["sessions"] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013
def test_an_unapproved_logout_sends_nothing(monkeypatch):
    api, calls, state = _identity_api(monkeypatch, [{"id": "s-1"}])
    with pytest.raises(RefusalError) as refused:
        api.logout_user("user-1")
    assert refused.value.reason == "WRITE_NOT_APPROVED"
    assert calls == []
    assert state["sessions"] == [{"id": "s-1"}]


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013
def test_an_unknown_user_is_refused(monkeypatch):
    api, calls, _ = _identity_api(monkeypatch, [])
    with pytest.raises(RefusalError) as refused:
        api.list_federated_identities("user-9")
    assert refused.value.reason == "USER_NOT_FOUND"
    with pytest.raises(RefusalError) as refused:
        api.logout_user("user-9", confirm=True)
    assert refused.value.reason == "USER_NOT_FOUND"
    assert [c for c in calls if c[0] == "POST"] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013
def test_the_master_realm_is_refused_before_any_request(monkeypatch):
    api, calls, _ = _identity_api(monkeypatch, [])
    monkeypatch.setenv("KEYCLOAK_REALM", "master")
    # Even a realm the catalog entitles is refused while it is the master realm.
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"master"}],
    )
    with pytest.raises(RefusalError) as refused:
        api.logout_user("user-1", confirm=True)
    assert refused.value.reason == "REALM_NOT_ALLOWED"
    assert calls == []
