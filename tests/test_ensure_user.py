"""Ensure a person's account exists, idempotently (row R008).

The write looks the user up by email and creates one only when absent: a
second identical call never creates a second user. It sets no password and
puts no credential in its reply. Mocked HTTP at the Api.request boundary
over an in-memory store: no network, no real person.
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
    "requiredActions": [],
}

OTHER_EMAIL = {
    "id": "user-2",
    "username": "person-one",
    "email": "someone-else@example.test",
    "firstName": "Other",
    "lastName": "Person",
    "enabled": True,
    "emailVerified": False,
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
    store = list(users)

    def request(method, endpoint, params=None, data=None):
        calls.append((method, endpoint, params, data))
        if (method, endpoint) == ("GET", "/admin/realms/application/users"):
            search = str((params or {}).get("search") or "").lower()
            return [
                user
                for user in store
                if search
                and (
                    user["email"].lower().startswith(search)
                    or user["username"].lower().startswith(search)
                )
            ]
        if (method, endpoint) == ("POST", "/admin/realms/application/users"):
            store.append(dict(data, id=f"user-{len(store) + 1}"))
            return {"status": "success"}
        raise AssertionError(f"unexpected request: {method} {endpoint}")

    monkeypatch.setattr(api, "request", request)
    return api, calls, store


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008
def test_ensure_twice_creates_one_user_and_reports_created_once(monkeypatch):
    api, calls, store = _users_api(monkeypatch, [])
    first = api.ensure_user(
        "person-one@example.test", first_name="Person", last_name="One", confirm=True
    )
    assert first["created"] is True
    second = api.ensure_user(
        "person-one@example.test", first_name="Person", last_name="One", confirm=True
    )
    assert second["created"] is False
    posts = [call for call in calls if call[0] == "POST"]
    assert len(posts) == 1
    assert len([u for u in store if u["email"] == "person-one@example.test"]) == 1


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008
def test_an_unapproved_ensure_sends_nothing(monkeypatch):
    api, calls, store = _users_api(monkeypatch, [])
    with pytest.raises(RefusalError) as refused:
        api.ensure_user("person-one@example.test")
    assert refused.value.reason == "WRITE_NOT_APPROVED"
    assert calls == []
    assert store == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008
def test_the_username_defaults_to_the_email_local_part_and_no_credential_is_set(
    monkeypatch,
):
    api, calls, store = _users_api(monkeypatch, [])
    api.ensure_user("person-one@example.test", confirm=True)
    posts = [call for call in calls if call[0] == "POST"]
    body = posts[0][3]
    assert body["username"] == "person-one"
    assert not any("password" in str(key).lower() for key in body)


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008
def test_a_taken_username_with_a_different_email_is_refused(monkeypatch):
    api, calls, store = _users_api(monkeypatch, [OTHER_EMAIL])
    with pytest.raises(RefusalError) as refused:
        api.ensure_user("person-one@example.test", confirm=True)
    assert refused.value.reason == "USERNAME_TAKEN"
    assert [call for call in calls if call[0] == "POST"] == []
    assert store == [OTHER_EMAIL]


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008
def test_an_existing_account_is_returned_unchanged(monkeypatch):
    api, calls, store = _users_api(monkeypatch, [PERSON_ONE])
    result = api.ensure_user(
        "person-one@example.test", first_name="Changed", confirm=True
    )
    assert result["created"] is False
    assert result["user"]["firstName"] == "Person"
    assert [call for call in calls if call[0] == "POST"] == []
    assert store == [PERSON_ONE]
