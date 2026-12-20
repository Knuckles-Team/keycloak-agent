"""The served surface's effect table (rows R002.4 and R002.5).

The connector serves 66 tools and every one carries a declared effect: a
write is served destructive and explicitly declared — on the Api method the
suffix match resolves for the facade tools, on the served tool function for
the hand-written tools — and a read is served read-only. The table below is
keyed by served name and completeness is checked in BOTH directions, so a
tool served without an entry fails this enumeration. The facade
declarations come from ONE mechanism (``keycloak_agent/api/_effects.py``)
keyed on each Api method's OWN declared HTTP verb, never on the tool name;
a method that sends no inferable verb of its own (the delegating rotate
method) declares ``__http_method__`` itself. The client-secret endpoint read
is the one credential-endpoint read and carries its explicit marker-only
treatment: a credential-shaped value minted at run time appears nowhere in
its result.
"""

from __future__ import annotations

import asyncio
import importlib
import inspect
import json
import pkgutil
import secrets
from typing import Any
from unittest.mock import MagicMock

import pytest
from scion_sdk.mcp.destructive import is_declared_destructive
from scion_sdk.mcp.method_tools import operation_verb
from scion_sdk.mcp.secret_redaction import REDACTED

from keycloak_agent.api._effects import WRITE_VERBS

PACKAGE = "keycloak_agent"

#: The effect every served tool carries, by served name: a write is gated and
#: declared, a read stays a read.
EFFECTS: dict[str, str] = {
    # -- facade writes: the person-lifecycle rows (connector-identity) ------
    "keycloak_add_realm_roles_to_user": "write",
    "keycloak_add_user_to_group": "write",
    "keycloak_create_user": "write",
    "keycloak_delete_user": "write",
    "keycloak_ensure_user": "write",
    "keycloak_logout_user": "write",
    "keycloak_remove_realm_roles_from_user": "write",
    "keycloak_remove_user_from_group": "write",
    "keycloak_reset_password": "write",
    "keycloak_send_actions_email": "write",
    "keycloak_set_user_enabled": "write",
    "keycloak_update_user": "write",
    # -- facade writes: clients and realms ------------------------------------
    "keycloak_create_client": "write",
    "keycloak_delete_client": "write",
    "keycloak_regenerate_client_secret": "write",
    "keycloak_regenerate_client_secret_by_client_id": "write",
    "keycloak_create_realm": "write",
    "keycloak_delete_realm": "write",
    # -- hand-written writes: create, delete, ingest -------------------------
    "keycloak_agent_attack_detection_delete_attack_detection_brute_force_users": "write",
    "keycloak_agent_authentication_create_authentication_flows": "write",
    "keycloak_agent_authentication_delete_authentication_flows_by_id": "write",
    "keycloak_agent_components_create_components": "write",
    "keycloak_agent_components_delete_components_by_id": "write",
    "keycloak_agent_groups_create_groups": "write",
    "keycloak_agent_groups_delete_groups_by_group_id": "write",
    "keycloak_agent_idps_create_identity_provider_instances": "write",
    "keycloak_agent_idps_delete_identity_provider_instances_by_alias": "write",
    "keycloak_agent_organizations_create_organizations": "write",
    "keycloak_agent_organizations_delete_organizations_by_org_id": "write",
    "keycloak_agent_roles_create_roles": "write",
    "keycloak_agent_roles_delete_roles_by_role_name": "write",
    "keycloak_ingest_clients": "write",
    "keycloak_ingest_groups": "write",
    "keycloak_ingest_realms": "write",
    "keycloak_ingest_users": "write",
    # -- hand-written reads ---------------------------------------------------
    "keycloak_agent_authentication_get_authentication_flows_by_id": "read",
    "keycloak_agent_authentication_list_authentication_authenticator_providers": "read",
    "keycloak_agent_authentication_list_authentication_flows": "read",
    "keycloak_agent_components_get_components_by_id": "read",
    "keycloak_agent_components_list_components": "read",
    "keycloak_agent_groups_get_groups_by_group_id": "read",
    "keycloak_agent_groups_list_groups": "read",
    "keycloak_agent_idps_get_identity_provider_instances_by_alias": "read",
    "keycloak_agent_idps_list_identity_provider_instances": "read",
    "keycloak_agent_info_list_methods": "read",
    "keycloak_agent_info_method_details": "read",
    "keycloak_agent_info_search_methods": "read",
    "keycloak_agent_organizations_get_organizations_by_org_id": "read",
    "keycloak_agent_organizations_list_organizations": "read",
    "keycloak_agent_roles_get_roles_by_id_by_role_id": "read",
    "keycloak_agent_roles_get_roles_by_role_name": "read",
    "keycloak_agent_roles_list_roles": "read",
    "keycloak_agent_users_list_users_by_user_id_groups": "read",
    # -- facade reads ----------------------------------------------------------
    "keycloak_find_user_by_email": "read",
    "keycloak_get_user": "read",
    "keycloak_list_federated_identities": "read",
    "keycloak_list_group_members": "read",
    "keycloak_list_user_realm_roles": "read",
    "keycloak_list_users": "read",
    "keycloak_resolve_group": "read",
    "keycloak_find_client_by_client_id": "read",
    "keycloak_get_client": "read",
    "keycloak_get_client_secret": "read",
    "keycloak_list_clients": "read",
    "keycloak_get_realm": "read",
    "keycloak_list_realms": "read",
}

#: The facade writes this lane's mechanism declares: a client and realm
#: write whose verb the SDK infers, and the delegating rotate method whose
#: verb the method declares itself.
MECHANISM_DECLARED = {
    "create_client",
    "create_realm",
    "delete_client",
    "delete_realm",
    "regenerate_client_secret",
    "regenerate_client_secret_by_client_id",
}


def _api_methods() -> dict[str, Any]:
    """The public Api methods of ``keycloak_agent.api``, by method name."""
    api_pkg = importlib.import_module("keycloak_agent.api")
    methods: dict[str, Any] = {}
    for module in pkgutil.iter_modules(api_pkg.__path__):
        mod = importlib.import_module(f"keycloak_agent.api.{module.name}")
        for _, cls in inspect.getmembers(mod, inspect.isclass):
            if cls.__module__ != mod.__name__ or cls.__name__.endswith("Base"):
                continue
            for name, fn in vars(cls).items():
                if callable(fn) and not name.startswith("_"):
                    methods.setdefault(name, fn)
    return methods


def _served_functions(mcp: Any) -> dict[str, Any]:
    """The served tool functions keyed by tool name.

    A hand-written tool carries its SDK declaration on the served function
    itself, so the declarations are read from the server's tool components.
    """
    fns: dict[str, Any] = {}
    provider = getattr(mcp, "local_provider", None) or getattr(
        mcp, "_local_provider", None
    )
    for component in getattr(provider, "_components", {}).values():
        fn = getattr(component, "fn", None)
        if fn is not None and getattr(component, "name", None):
            fns[str(component.name)] = fn
    return fns


@pytest.fixture(scope="module")
def served() -> tuple[dict[str, object], Any]:
    """The tools the connector serves and its server, from an offline build."""
    from scion_sdk.connector import build_server

    async def _listed():
        _, mcp = build_server(
            PACKAGE, command_args=["--transport", "stdio", "--auth-type", "none"]
        )
        return {tool.name: tool for tool in await mcp.list_tools()}, mcp

    return asyncio.run(_listed())


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4
def test_the_effect_table_matches_the_served_surface(served):
    tools, _mcp = served
    assert set(EFFECTS) == set(tools)


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4
def test_every_write_tool_is_served_destructive_and_explicitly_declared(served):
    tools, mcp = served
    methods = _api_methods()
    fns = _served_functions(mcp)
    for name, effect in sorted(EFFECTS.items()):
        if effect != "write":
            continue
        annotations = tools[name].annotations
        assert annotations.read_only_hint is False
        assert annotations.destructive_hint is True
        meth = next(
            (mn for mn in methods if name.endswith("_" + mn) or name == mn), None
        )
        owner = methods[meth] if meth else None
        if owner is not None:
            assert is_declared_destructive(owner) is True, name
        else:
            fn = fns.get(name)
            assert fn is not None, name
            assert is_declared_destructive(fn) is True, name


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4
def test_every_read_tool_is_served_read_only(served):
    tools, _mcp = served
    for name, effect in sorted(EFFECTS.items()):
        if effect != "read":
            continue
        annotations = tools[name].annotations
        assert annotations.read_only_hint is True, name
        assert annotations.destructive_hint is not True, name


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4
def test_the_mechanism_declares_every_write_verb_method():
    methods = _api_methods()
    write_verbs = [
        name
        for name, fn in sorted(methods.items())
        if (getattr(fn, "__http_method__", None) or operation_verb(fn)) in WRITE_VERBS
    ]
    for name in MECHANISM_DECLARED:
        assert name in write_verbs, name
    for name in write_verbs:
        assert is_declared_destructive(methods[name]) is True, name
    # The declaration, not the verb, is the control: two person-lifecycle
    # writes send more than one verb literal and infer no single verb, yet
    # they stay declared (rows R006-R013).
    from keycloak_agent.api.api_client_users import Api as UsersApi

    assert is_declared_destructive(UsersApi.update_user) is True
    assert is_declared_destructive(UsersApi.set_user_enabled) is True


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4
def test_the_regenerate_by_client_id_write_declares_its_verb(served):
    from keycloak_agent.api.api_client_clients import Api as ClientsApi

    assert ClientsApi.regenerate_client_secret_by_client_id.__http_method__ == "POST"
    assert (
        is_declared_destructive(ClientsApi.regenerate_client_secret_by_client_id)
        is True
    )
    tools, _mcp = served
    annotations = tools["keycloak_regenerate_client_secret_by_client_id"].annotations
    assert annotations.read_only_hint is False
    assert annotations.destructive_hint is True


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.5
def test_the_client_secret_read_is_served_read_only_and_marker_only(served):
    from keycloak_agent.api.api_client_clients import Api as ClientsApi

    tools, _mcp = served
    annotations = tools["keycloak_get_client_secret"].annotations
    assert annotations.read_only_hint is True
    assert annotations.destructive_hint is not True

    credential = "kc_secret_" + secrets.token_urlsafe(24)
    api = object.__new__(ClientsApi)
    api.request = MagicMock(return_value={"type": "secret", "value": credential})
    out = api.get_client_secret("master", "uuid-1")
    assert out["client_secret"] == REDACTED
    assert credential not in json.dumps(out)
