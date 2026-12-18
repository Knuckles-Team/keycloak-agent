"""Every person-lifecycle write tool declares the destructive effect class.

The bound proof enumerates the SERVED tools: the connector is built offline
and every tool the users API serves is listed, then checked against the
effect table below — each write gated, each read a read. The table is keyed
by served name and completeness is checked in both directions, so a tool
added to the users API without an entry fails the enumeration; a write that
names no destructive token (update, ensure, map, send, set, add) is gated
by its ``destructive_operation`` declaration and never by its name, and a
write whose method declares nothing fails the declaration check even where
the SDK would gate it by verb or name token.
"""

from __future__ import annotations

import asyncio

import pytest
from scion_sdk.mcp.destructive import is_declared_destructive

from keycloak_agent.api.api_client_users import Api

PACKAGE = "keycloak_agent"

#: The effect every served person-lifecycle tool must carry, by served name:
#: a gated write declares the destructive effect, a read stays a read.
EFFECTS: dict[str, str] = {
    "keycloak_create_user": "write",
    "keycloak_delete_user": "write",
    "keycloak_reset_password": "write",
    "keycloak_ensure_user": "write",
    "keycloak_update_user": "write",
    "keycloak_set_user_enabled": "write",
    "keycloak_add_user_to_group": "write",
    "keycloak_remove_user_from_group": "write",
    "keycloak_add_realm_roles_to_user": "write",
    "keycloak_remove_realm_roles_from_user": "write",
    "keycloak_send_actions_email": "write",
    "keycloak_logout_user": "write",
    "keycloak_list_users": "read",
    "keycloak_get_user": "read",
    "keycloak_find_user_by_email": "read",
    "keycloak_resolve_group": "read",
    "keycloak_list_group_members": "read",
    "keycloak_list_user_realm_roles": "read",
    "keycloak_list_federated_identities": "read",
}

#: The name tokens a harmless write tool may carry; such a tool is gated by
#: its declaration, never by the SDK's name or verb tokens.
HARMLESS_TOKENS = frozenset({"update", "ensure", "map", "send", "set", "add"})


def _users_api_methods() -> set[str]:
    """The public operations the users API defines, each served as one tool."""
    return {
        name
        for name, value in vars(Api).items()
        if not name.startswith("_") and callable(value)
    }


@pytest.fixture(scope="module")
def served() -> dict[str, object]:
    """The tools the connector serves, by served name, from an offline build."""
    from scion_sdk.connector import build_server

    async def _listed():
        _, mcp = build_server(
            PACKAGE, command_args=["--transport", "stdio", "--auth-type", "none"]
        )
        return {tool.name: tool for tool in await mcp.list_tools()}

    return asyncio.run(_listed())


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006
def test_every_served_person_lifecycle_tool_carries_its_declared_effect(served):
    served_names = {f"keycloak_{method}" for method in _users_api_methods()}
    assert served_names == set(EFFECTS)
    for name in sorted(served_names):
        assert name in served
        annotations = served[name].annotations
        if EFFECTS[name] == "write":
            assert annotations.read_only_hint is False
            assert annotations.destructive_hint is True
        else:
            assert annotations.read_only_hint is True
            assert annotations.destructive_hint is False


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006
def test_every_person_lifecycle_write_method_declares_the_destructive_operation():
    for tool_name, effect in sorted(EFFECTS.items()):
        if effect != "write":
            continue
        method = getattr(Api, tool_name.removeprefix("keycloak_"))
        assert is_declared_destructive(method) is True


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
def test_harmless_name_write_tools_are_gated_in_the_served_surface(served):
    users_methods = _users_api_methods()
    met: list[str] = []
    for name in sorted(served):
        if name.removeprefix("keycloak_") not in users_methods:
            continue
        if not set(name.casefold().split("_")) & HARMLESS_TOKENS:
            continue
        met.append(name)
        assert served[name].annotations.read_only_hint is False
        assert served[name].annotations.destructive_hint is True
    assert met


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007
def test_every_person_lifecycle_read_tool_stays_a_read(served):
    reads = sorted(name for name, effect in EFFECTS.items() if effect == "read")
    assert reads
    for name in reads:
        annotations = served[name].annotations
        assert annotations.read_only_hint is True
        assert annotations.destructive_hint is False
