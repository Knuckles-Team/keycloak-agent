"""Find a person's account by exact email (row R007).

The admin search is a prefix match, so the tool filters the reply to
equality and returns zero or one user, never a list of near matches.
Mocked HTTP at the Api.request boundary over an in-memory store: no
network, no real person.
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
    "requiredActions": ["VERIFY_EMAIL"],
}

PERSON_TWO = {
    "id": "user-2",
    "username": "person-two",
    "email": "person-two@example.test",
    "firstName": "Person",
    "lastName": "Two",
    "enabled": True,
    "emailVerified": True,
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

    def request(method, endpoint, params=None, data=None):
        calls.append((method, endpoint, params, data))
        if (method, endpoint) == ("GET", "/admin/realms/application/users"):
            search = str((params or {}).get("search") or "").lower()
            return [
                user
                for user in users
                if search
                and (
                    user["email"].lower().startswith(search)
                    or user["username"].lower().startswith(search)
                )
            ]
        if (method, endpoint) == (
            "GET",
            "/admin/realms/application/users/user-1/groups",
        ):
            return [{"id": "group-1", "name": "people", "path": "/people"}]
        raise AssertionError(f"unexpected request: {method} {endpoint}")

    monkeypatch.setattr(api, "request", request)
    return api, calls


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007
def test_exact_email_returns_one_user_and_a_prefix_returns_none(monkeypatch):
    api, calls = _users_api(monkeypatch, [PERSON_ONE, PERSON_TWO])
    found = api.find_user_by_email("person-one@example.test")
    assert found["found"] is True
    assert found["user"]["id"] == "user-1"
    assert found["user"]["groups"] == ["people"]
    # A prefix of the real email near-matches the admin search, and the
    # equality filter drops it: no near match is ever returned.
    near = api.find_user_by_email("person-one@example.t")
    assert near == {"found": False}
    assert all(method == "GET" for method, _, _, _ in calls)


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007
def test_the_match_is_case_insensitive(monkeypatch):
    api, _ = _users_api(monkeypatch, [PERSON_ONE, PERSON_TWO])
    found = api.find_user_by_email("Person-One@Example.TEST")
    assert found["user"]["id"] == "user-1"


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007
def test_two_accounts_sharing_the_email_are_refused(monkeypatch):
    twin = dict(PERSON_ONE, id="user-3", username="person-one-twin")
    api, _ = _users_api(monkeypatch, [PERSON_ONE, PERSON_TWO, twin])
    with pytest.raises(RefusalError) as refused:
        api.find_user_by_email("person-one@example.test")
    assert refused.value.reason == "MULTIPLE_USERS_SHARE_EMAIL"


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007
def test_an_invalid_email_is_refused_before_any_request(monkeypatch):
    api, calls = _users_api(monkeypatch, [PERSON_ONE, PERSON_TWO])
    with pytest.raises(RefusalError) as refused:
        api.find_user_by_email("not-an-email")
    assert refused.value.reason == "INVALID_EMAIL"
    assert calls == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007
def test_the_master_realm_is_refused_before_any_request(monkeypatch):
    api, calls = _users_api(monkeypatch, [PERSON_ONE, PERSON_TWO])
    monkeypatch.setenv("KEYCLOAK_REALM", "master")
    # Even a realm the catalog entitles is refused while it is the master realm.
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"master"}],
    )
    with pytest.raises(RefusalError) as refused:
        api.find_user_by_email("person-one@example.test")
    assert refused.value.reason == "REALM_NOT_ALLOWED"
    assert calls == []
