"""Update a user and disable or enable it (row R009).

Both write tools read the representation, merge, write and re-read;
disabling keeps the account and its history and is reversible, and
setting the state the user already holds reports ``changed: false``.
Mocked HTTP at the Api.request boundary: no network, no real person.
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
    "emailVerified": False,
    "attributes": {"dept": "eng", "office": "main"},
    "requiredActions": [],
}


def _users_api(monkeypatch, users):
    """A users Api over an in-memory store; every request is recorded."""
    monkeypatch.setenv("KEYCLOAK_REALM", "application")
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"application"}],
    )
    api = object.__new__(Api)
    calls: list = []
    store = dict(users[0]) if users else {}

    def request(method, endpoint, params=None, data=None):
        calls.append((method, endpoint, params, data))
        if endpoint.startswith("/admin/realms/application/users/"):
            if not store:
                raise Exception("API error: 404")
            if method == "GET":
                return dict(store)
            if method == "PUT":
                store.clear()
                store.update(data)
                return {"status": "success"}
        raise AssertionError(f"unexpected request: {method} {endpoint}")

    monkeypatch.setattr(api, "request", request)
    return api, calls, store


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
def test_disable_twice_reports_changed_once_and_keeps_attributes(monkeypatch):
    api, calls, store = _users_api(monkeypatch, [PERSON_ONE])
    first = api.set_user_enabled("user-1", False, confirm=True)
    assert first["changed"] is True
    assert first["user"]["enabled"] is False
    assert first["user"]["attributes"] == {"dept": "eng", "office": "main"}
    second = api.set_user_enabled("user-1", False, confirm=True)
    assert second["changed"] is False
    puts = [call for call in calls if call[0] == "PUT"]
    assert len(puts) == 1
    assert store["attributes"] == {"dept": "eng", "office": "main"}


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
def test_disabling_is_reversible(monkeypatch):
    api, _, store = _users_api(monkeypatch, [PERSON_ONE])
    api.set_user_enabled("user-1", False, confirm=True)
    again = api.set_user_enabled("user-1", True, confirm=True)
    assert again["changed"] is True
    assert again["user"]["enabled"] is True


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
def test_update_merges_attributes_it_was_not_given(monkeypatch):
    api, _, store = _users_api(monkeypatch, [PERSON_ONE])
    result = api.update_user("user-1", attributes={"office": "branch"}, confirm=True)
    assert result["changed"] is True
    assert result["user"]["attributes"] == {"dept": "eng", "office": "branch"}
    assert store["attributes"] == {"dept": "eng", "office": "branch"}


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
def test_update_setting_the_same_state_reports_not_changed(monkeypatch):
    api, calls, _ = _users_api(monkeypatch, [PERSON_ONE])
    result = api.update_user("user-1", first_name="Person", confirm=True)
    assert result["changed"] is False
    assert [call for call in calls if call[0] == "PUT"] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
def test_an_unknown_user_is_refused(monkeypatch):
    api, calls, _ = _users_api(monkeypatch, [])
    with pytest.raises(RefusalError) as refused:
        api.update_user("user-9", first_name="Nobody", confirm=True)
    assert refused.value.reason == "USER_NOT_FOUND"
    assert [call for call in calls if call[0] in ("PUT", "POST")] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
def test_an_unapproved_update_sends_nothing(monkeypatch):
    api, calls, store = _users_api(monkeypatch, [PERSON_ONE])
    with pytest.raises(RefusalError) as refused:
        api.set_user_enabled("user-1", False)
    assert refused.value.reason == "WRITE_NOT_APPROVED"
    assert calls == []
    assert store["enabled"] is True


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
def test_an_invalid_email_argument_is_refused(monkeypatch):
    api, calls, _ = _users_api(monkeypatch, [PERSON_ONE])
    with pytest.raises(RefusalError) as refused:
        api.update_user("user-1", email="not-an-email", confirm=True)
    assert refused.value.reason == "INVALID_ARGUMENT"
    assert calls == []
