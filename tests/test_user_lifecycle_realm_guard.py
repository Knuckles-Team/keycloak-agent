"""The person-lifecycle realm guard (row R006): the application realm only.

The guard reads the KEYCLOAK_REALM connector setting, refuses the master
realm and any realm outside the entitled catalog before any request, and
refuses an unapproved write with the typed WRITE_NOT_APPROVED code.
"""

import pytest
from scion_sdk.exceptions import RefusalError

from keycloak_agent.api.api_client_users import Api
from keycloak_agent.mcp import _guard


def _users_api(monkeypatch):
    """A users Api whose request boundary records every call (no network)."""
    api = object.__new__(Api)
    calls: list = []
    monkeypatch.setattr(api, "request", lambda *a, **k: calls.append(a) or [])
    return api, calls


def _entitlement(monkeypatch, entitled):
    monkeypatch.setattr(
        _guard,
        "_entitled",
        lambda namespace, names: [n for n in names if n in entitled],
    )


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006
def test_master_realm_is_refused_before_any_request(monkeypatch):
    monkeypatch.setenv("KEYCLOAK_REALM", "master")
    # Even a realm the catalog entitles is refused while it is the master realm.
    _entitlement(monkeypatch, {"master"})
    api, calls = _users_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        realm = _guard.resolve_realm()
        api.get_user(realm, "user-1")
    assert refused.value.reason == "REALM_NOT_ALLOWED"
    assert calls == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006
def test_realm_outside_the_entitled_catalog_is_refused(monkeypatch):
    monkeypatch.setenv("KEYCLOAK_REALM", "other-realm")
    _entitlement(monkeypatch, {"application"})
    api, calls = _users_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        realm = _guard.resolve_realm()
        api.list_users(realm)
    assert refused.value.reason == "REALM_NOT_ALLOWED"
    assert calls == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006
def test_unreadable_catalog_refuses_rather_than_widening(monkeypatch):
    monkeypatch.setenv("KEYCLOAK_REALM", "application")

    def _unavailable(namespace, names):
        raise PermissionError("realm entitlement resolver unavailable")

    monkeypatch.setattr(_guard, "_entitled", _unavailable)
    api, calls = _users_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        _guard.resolve_realm()
    assert refused.value.reason == "REALM_NOT_ALLOWED"
    assert calls == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006
def test_unset_or_blank_realm_setting_is_refused(monkeypatch):
    monkeypatch.delenv("KEYCLOAK_REALM", raising=False)
    api, calls = _users_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        _guard.resolve_realm()
    assert refused.value.reason == "REALM_NOT_ALLOWED"
    assert calls == []


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006
def test_entitled_application_realm_is_returned(monkeypatch):
    monkeypatch.setenv("KEYCLOAK_REALM", "application")
    _entitlement(monkeypatch, {"application"})
    assert _guard.resolve_realm() == "application"


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006
def test_unapproved_write_is_refused_and_sends_nothing(monkeypatch):
    monkeypatch.setenv("KEYCLOAK_REALM", "application")
    _entitlement(monkeypatch, {"application"})
    api, calls = _users_api(monkeypatch)
    with pytest.raises(RefusalError) as refused:
        _guard.require_write_approval(False, "creating an account")
        api.create_user(_guard.resolve_realm(), "person-one")
    assert refused.value.reason == "WRITE_NOT_APPROVED"
    assert calls == []
    # The same approval lets the write proceed.
    _guard.require_write_approval(True, "creating an account")
