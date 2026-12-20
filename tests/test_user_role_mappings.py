"""Realm role mappings of a user (row R011).

The three tools read the direct and effective mappings apart and write
idempotently; a role whose name is in ``KEYCLOAK_PRIVILEGED_ROLES`` is
refused without the approval of the privileged-role confirmation.
Mocked HTTP at the Api.request boundary over an in-memory store: no
network, no real person.
"""

import pytest
from scion_sdk.exceptions import RefusalError

from keycloak_agent.api.api_client_users import Api
from keycloak_agent.mcp import _guard

EMPLOYEE = {"id": "role-1", "name": "employee"}
MANAGER = {"id": "role-2", "name": "manager"}
ADMIN = {"id": "role-3", "name": "admin"}


def _roles_api(monkeypatch, direct):
    """A users Api over in-memory role mappings; requests recorded."""
    monkeypatch.setenv("KEYCLOAK_REALM", "application")
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"application"}],
    )
    api = object.__new__(Api)
    calls: list = []
    held = [dict(role) for role in direct]
    by_name = {role["name"]: role for role in (EMPLOYEE, MANAGER, ADMIN)}

    def request(method, endpoint, params=None, data=None):
        calls.append((method, endpoint, params, data))
        if endpoint == "/admin/realms/application/users/user-1":
            if method != "GET":
                raise AssertionError(f"unexpected request: {method} {endpoint}")
            return {"id": "user-1", "username": "person-one"}
        if endpoint == "/admin/realms/application/users/user-9":
            raise Exception("API error: 404")
        if endpoint.startswith(
            "/admin/realms/application/users/user-1/role-mappings/realm"
        ):
            base = "/admin/realms/application/users/user-1/role-mappings/realm"
            if endpoint == base:
                if method == "GET":
                    return [dict(role) for role in held]
                if method == "POST":
                    for entry in data or []:
                        role = by_name.get(str(entry.get("name")))
                        if role is not None and role not in held:
                            held.append(dict(role))
                    return {"status": "success"}
                if method == "DELETE":
                    names = {str(entry.get("name")) for entry in data or []}
                    held[:] = [role for role in held if role["name"] not in names]
                    return {"status": "success"}
            if endpoint == f"{base}/composite":
                # Effective: the direct mappings plus what a group grants.
                return [dict(role) for role in held] + [dict(MANAGER)]
            raise AssertionError(f"unexpected request: {method} {endpoint}")
        if endpoint.startswith("/admin/realms/application/roles/"):
            name = endpoint.rsplit("/", 1)[-1]
            role = by_name.get(name)
            if role is None:
                raise Exception("API error: 404")
            return dict(role)
        raise AssertionError(f"unexpected request: {method} {endpoint}")

    monkeypatch.setattr(api, "request", request)
    return api, calls, held


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
def test_privileged_role_is_refused_without_its_own_approval(monkeypatch):
    monkeypatch.setenv("KEYCLOAK_PRIVILEGED_ROLES", "admin")
    api, calls, held = _roles_api(monkeypatch, [EMPLOYEE])
    with pytest.raises(RefusalError) as refused:
        api.add_realm_roles_to_user("user-1", ["employee", "admin"], confirm=True)
    assert refused.value.reason == "PRIVILEGED_ROLE_NOT_APPROVED"
    assert [c for c in calls if c[0] == "POST"] == []
    assert [role["name"] for role in held] == ["employee"]
    # The same mapping carrying the privileged approval goes through.
    granted = api.add_realm_roles_to_user(
        "user-1", ["admin"], confirm=True, privileged_confirm=True
    )
    assert granted["changed"] is True
    assert [role["name"] for role in held] == ["employee", "admin"]


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
def test_the_privileged_set_is_read_once_per_call(monkeypatch):
    monkeypatch.setenv("KEYCLOAK_PRIVILEGED_ROLES", "admin")
    api, _, _ = _roles_api(monkeypatch, [EMPLOYEE])
    with pytest.raises(RefusalError) as refused:
        api.add_realm_roles_to_user("user-1", ["admin"], confirm=True)
    assert refused.value.reason == "PRIVILEGED_ROLE_NOT_APPROVED"
    # The next call reads the setting again: with the role no longer
    # privileged, the same write goes through.
    monkeypatch.setenv("KEYCLOAK_PRIVILEGED_ROLES", "")
    granted = api.add_realm_roles_to_user("user-1", ["admin"], confirm=True)
    assert granted["changed"] is True


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
def test_adding_a_held_role_reports_not_changed(monkeypatch):
    api, calls, held = _roles_api(monkeypatch, [EMPLOYEE])
    first = api.add_realm_roles_to_user("user-1", ["employee"], confirm=True)
    assert first["changed"] is False
    assert [c for c in calls if c[0] == "POST"] == []
    second = api.add_realm_roles_to_user("user-1", ["manager"], confirm=True)
    assert second["changed"] is True
    assert len([c for c in calls if c[0] == "POST"]) == 1
    assert [role["name"] for role in held] == ["employee", "manager"]


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
def test_removing_an_unheld_role_reports_not_changed(monkeypatch):
    api, calls, held = _roles_api(monkeypatch, [EMPLOYEE])
    nothing = api.remove_realm_roles_from_user("user-1", ["manager"], confirm=True)
    assert nothing["changed"] is False
    assert [c for c in calls if c[0] == "DELETE"] == []
    removed = api.remove_realm_roles_from_user("user-1", ["employee"], confirm=True)
    assert removed["changed"] is True
    assert held == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
def test_list_marks_direct_and_effective_apart(monkeypatch):
    api, calls, _ = _roles_api(monkeypatch, [EMPLOYEE])
    listed = api.list_user_realm_roles("user-1")
    assert listed["direct"] == ["employee"]
    assert listed["effective"] == ["employee", "manager"]
    assert all(method == "GET" for method, _, _, _ in calls)


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
def test_an_unknown_role_is_refused(monkeypatch):
    api, calls, _ = _roles_api(monkeypatch, [EMPLOYEE])
    with pytest.raises(RefusalError) as refused:
        api.add_realm_roles_to_user("user-1", ["ghost"], confirm=True)
    assert refused.value.reason == "ROLE_NOT_FOUND"
    assert [c for c in calls if c[0] == "POST"] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
def test_an_unknown_user_is_refused(monkeypatch):
    api, calls, _ = _roles_api(monkeypatch, [EMPLOYEE])
    with pytest.raises(RefusalError) as refused:
        api.add_realm_roles_to_user("user-9", ["employee"], confirm=True)
    assert refused.value.reason == "USER_NOT_FOUND"
    assert [c for c in calls if c[0] == "POST"] == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
def test_an_unapproved_role_write_sends_nothing(monkeypatch):
    api, calls, _ = _roles_api(monkeypatch, [EMPLOYEE])
    with pytest.raises(RefusalError) as refused:
        api.add_realm_roles_to_user("user-1", ["employee"])
    assert refused.value.reason == "WRITE_NOT_APPROVED"
    assert calls == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
def test_the_master_realm_is_refused_before_any_request(monkeypatch):
    api, calls, _ = _roles_api(monkeypatch, [EMPLOYEE])
    monkeypatch.setenv("KEYCLOAK_REALM", "master")
    # Even a realm the catalog entitles is refused while it is the master realm.
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"master"}],
    )
    with pytest.raises(RefusalError) as refused:
        api.add_realm_roles_to_user("user-1", ["employee"], confirm=True)
    assert refused.value.reason == "REALM_NOT_ALLOWED"
    assert calls == []
