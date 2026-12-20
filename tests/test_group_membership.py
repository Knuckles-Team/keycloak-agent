"""Group membership: add, remove and list (row R010).

The three tools resolve the group by name or full path and are
idempotent: adding a member that is in the group, or removing one that
is not, returns ``changed: false``. An unknown group is refused and is
never created. Mocked HTTP at the Api.request boundary over an
in-memory store: no network, no real person.
"""

from urllib.parse import unquote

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

PEOPLE = {"id": "group-1", "name": "people", "path": "/people"}
ENG = {"id": "group-2", "name": "eng", "path": "/people/eng"}
TWINS = {"id": "group-3", "name": "people", "path": "/others/people"}


def _group_api(monkeypatch, groups, memberships):
    """A users Api over in-memory groups and memberships; requests recorded."""
    monkeypatch.setenv("KEYCLOAK_REALM", "application")
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"application"}],
    )
    api = object.__new__(Api)
    calls: list = []
    groups = {g["id"]: dict(g) for g in groups}
    memberships = {gid: set(ids) for gid, ids in memberships.items()}

    def request(method, endpoint, params=None, data=None):
        calls.append((method, endpoint, params, data))
        if endpoint == "/admin/realms/application/users/user-1":
            if method != "GET":
                raise AssertionError(f"unexpected request: {method} {endpoint}")
            return dict(PERSON_ONE)
        if endpoint == "/admin/realms/application/users/user-9":
            raise Exception("API error: 404")
        if endpoint == "/admin/realms/application/groups":
            search = str((params or {}).get("search") or "").lower()
            return [
                dict(g)
                for g in groups.values()
                if search and g["name"].lower().startswith(search)
            ]
        if endpoint.startswith("/admin/realms/application/group-by-path/"):
            path = unquote(endpoint.rsplit("/", 1)[-1])
            for g in groups.values():
                if g["path"] == path:
                    return dict(g)
            raise Exception("API error: 404")
        if endpoint.startswith("/admin/realms/application/users/user-1/groups/"):
            group_id = endpoint.rsplit("/", 1)[-1]
            if method == "PUT":
                memberships.setdefault(group_id, set()).add("user-1")
                return {"status": "success"}
            if method == "DELETE":
                memberships.get(group_id, set()).discard("user-1")
                return {"status": "success"}
            raise AssertionError(f"unexpected request: {method} {endpoint}")
        if endpoint == "/admin/realms/application/users/user-1/groups":
            return [
                dict(groups[gid])
                for gid in memberships
                if "user-1" in memberships[gid] and gid in groups
            ]
        if endpoint.startswith(
            "/admin/realms/application/groups/"
        ) and endpoint.endswith("/members"):
            group_id = endpoint.split("/")[5]
            return [
                dict(PERSON_ONE)
                for gid, ids in memberships.items()
                if gid == group_id and "user-1" in ids
            ]
        raise AssertionError(f"unexpected request: {method} {endpoint}")

    monkeypatch.setattr(api, "request", request)
    return api, calls, groups, memberships


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010
def test_add_and_remove_are_idempotent_and_unknown_group_is_refused(monkeypatch):
    api, calls, groups, _ = _group_api(monkeypatch, [PEOPLE, ENG], {})
    first = api.add_user_to_group("user-1", "people", confirm=True)
    assert first["changed"] is True
    second = api.add_user_to_group("user-1", "people", confirm=True)
    assert second["changed"] is False
    removed = api.remove_user_from_group("user-1", "people", confirm=True)
    assert removed["changed"] is True
    again = api.remove_user_from_group("user-1", "people", confirm=True)
    assert again["changed"] is False
    assert len([c for c in calls if c[0] == "PUT"]) == 1
    assert len([c for c in calls if c[0] == "DELETE"]) == 1
    # An unknown group is refused and is never created by these tools.
    with pytest.raises(RefusalError) as refused:
        api.add_user_to_group("user-1", "nowhere", confirm=True)
    assert refused.value.reason == "GROUP_NOT_FOUND"
    assert set(groups) == {"group-1", "group-2"}


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010
def test_an_ambiguous_group_name_is_refused_but_a_full_path_names_one(
    monkeypatch,
):
    api, _, _, _ = _group_api(monkeypatch, [PEOPLE, TWINS], {})
    with pytest.raises(RefusalError) as refused:
        api.resolve_group("people")
    assert refused.value.reason == "GROUP_AMBIGUOUS"
    resolved = api.resolve_group("/others/people")
    assert resolved["group"]["id"] == "group-3"


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010
def test_an_unapproved_membership_write_sends_nothing(monkeypatch):
    api, calls, _, memberships = _group_api(monkeypatch, [PEOPLE], {})
    with pytest.raises(RefusalError) as refused:
        api.add_user_to_group("user-1", "people")
    assert refused.value.reason == "WRITE_NOT_APPROVED"
    with pytest.raises(RefusalError) as refused:
        api.remove_user_from_group("user-1", "people")
    assert refused.value.reason == "WRITE_NOT_APPROVED"
    assert calls == []
    assert memberships == {}


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010
def test_an_unknown_user_is_refused(monkeypatch):
    api, _, _, _ = _group_api(monkeypatch, [PEOPLE], {})
    with pytest.raises(RefusalError) as refused:
        api.add_user_to_group("user-9", "people", confirm=True)
    assert refused.value.reason == "USER_NOT_FOUND"


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010
def test_list_members_reads_without_writing(monkeypatch):
    api, calls, _, _ = _group_api(monkeypatch, [PEOPLE], {"group-1": {"user-1"}})
    listed = api.list_group_members("people")
    assert [m["id"] for m in listed["members"]] == ["user-1"]
    assert listed["group"]["id"] == "group-1"
    assert all(method == "GET" for method, _, _, _ in calls)


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010
def test_the_master_realm_is_refused_before_any_request(monkeypatch):
    api, calls, _, _ = _group_api(monkeypatch, [PEOPLE], {})
    monkeypatch.setenv("KEYCLOAK_REALM", "master")
    # Even a realm the catalog entitles is refused while it is the master realm.
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in {"master"}],
    )
    with pytest.raises(RefusalError) as refused:
        api.add_user_to_group("user-1", "people", confirm=True)
    assert refused.value.reason == "REALM_NOT_ALLOWED"
    assert calls == []
