"""The config-bearing reads return named allowlist models (row R002.3).

The three served read tools that return identity-provider configuration or
authenticator-provider descriptors project the upstream reply into a named
pydantic allowlist model, so the served output schema is closed and the IdP
clientSecret — minted at run time in every fixture below, never a literal —
and every unlisted upstream field appear in no result.
"""

from __future__ import annotations

import asyncio
import json
import secrets
from types import SimpleNamespace

import pytest
from fastmcp import Client, FastMCP

from keycloak_agent.mcp import mcp_authentication, mcp_idps
from keycloak_agent.mcp.mcp_authentication import (
    register_authentication_tools,
)
from keycloak_agent.mcp.mcp_idps import register_idps_tools
from keycloak_agent.models import (
    AuthenticatorProvider,
    IdentityProviderConfigView,
    IdentityProviderInstance,
)

GET_TOOL = "keycloak_agent_idps_get_identity_provider_instances_by_alias"
LIST_TOOL = "keycloak_agent_idps_list_identity_provider_instances"
PROVIDERS_TOOL = (
    "keycloak_agent_authentication_list_authentication_authenticator_providers"
)

#: The exact field set of the identity-provider allowlist model.
_IDP_FIELDS = {
    "alias",
    "displayName",
    "internalId",
    "providerId",
    "enabled",
    "trustEmail",
    "linkOnly",
    "firstBrokerLoginFlowAlias",
    "config",
}

#: The name fragments a model field may never carry (row R002.3).
_SECRET_SHAPED = ("secret", "token", "password", "key")


def _upstream_idp() -> dict:
    """A fake upstream identity-provider representation.

    Its config map carries a clientSecret minted at run time plus an unknown
    upstream field; neither may reach a caller.
    """
    return {
        "alias": "corp-sso",
        "displayName": "Corporate SSO",
        "internalId": "idp-uuid-1",
        "providerId": "oidc",
        "enabled": True,
        "trustEmail": True,
        "linkOnly": False,
        "firstBrokerLoginFlowAlias": "first broker login",
        "config": {
            "clientId": "corp-app",
            "clientSecret": secrets.token_hex(16),
            "unknownUpstreamField": "not-allowlisted",
        },
    }


def _serve_with(register, module, fake_client, monkeypatch) -> FastMCP:
    """A server whose tools resolve their client to the fake."""
    monkeypatch.setattr(module, "get_client", lambda: fake_client)
    mcp = FastMCP("allowlist-probe")
    register(mcp)
    return mcp


async def _call_tool(mcp: FastMCP, name: str, arguments: dict) -> str:
    """Call one served tool in-process and return its JSON text content."""
    async with Client(mcp) as client:
        result = await client.call_tool(name, arguments)
    return "\n".join(
        block.text
        for block in result.content
        if isinstance(getattr(block, "text", None), str)
    )


@pytest.fixture(scope="module")
def served() -> dict[str, object]:
    """The tools the connector serves, by served name, from an offline build."""
    from scion_sdk.connector import build_server

    async def _listed():
        _, mcp = build_server(
            "keycloak_agent",
            command_args=["--transport", "stdio", "--auth-type", "none"],
        )
        return {tool.name: tool for tool in await mcp.list_tools()}

    return asyncio.run(_listed())


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3
def test_the_output_models_are_the_exact_allowlists():
    assert set(IdentityProviderInstance.model_fields) == _IDP_FIELDS
    assert set(IdentityProviderConfigView.model_fields) == {"clientId"}
    assert set(AuthenticatorProvider.model_fields) == {
        "id",
        "description",
        "displayName",
    }


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3
def test_no_output_model_field_name_carries_a_secret_token_password_or_key():
    for model in (
        IdentityProviderInstance,
        IdentityProviderConfigView,
        AuthenticatorProvider,
    ):
        for name in model.model_fields:
            assert not any(word in name.casefold() for word in _SECRET_SHAPED)


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3
async def test_the_idp_get_tool_returns_the_model_and_drops_the_secret_and_the_unknown_field(
    monkeypatch,
):
    upstream = _upstream_idp()
    secret = upstream["config"]["clientSecret"]
    fake = SimpleNamespace(
        get_identity_provider_instances_by_alias=lambda **kwargs: upstream
    )
    mcp = _serve_with(register_idps_tools, mcp_idps, fake, monkeypatch)
    text = await _call_tool(mcp, GET_TOOL, {"alias": "corp-sso", "realm": "master"})
    assert secret not in text
    assert "unknownUpstreamField" not in text
    data = json.loads(text)
    assert set(data) == _IDP_FIELDS
    assert data["alias"] == "corp-sso"
    assert data["config"] == {"clientId": "corp-app"}


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3
async def test_the_idp_list_tool_returns_models_and_drops_the_secret_and_the_unknown_field(
    monkeypatch,
):
    upstream = [
        _upstream_idp(),
        {
            "alias": "github",
            "internalId": "idp-uuid-2",
            "providerId": "github",
            "enabled": True,
        },
    ]
    secret = upstream[0]["config"]["clientSecret"]
    fake = SimpleNamespace(list_identity_provider_instances=lambda **kwargs: upstream)
    mcp = _serve_with(register_idps_tools, mcp_idps, fake, monkeypatch)
    text = await _call_tool(mcp, LIST_TOOL, {"realm": "master"})
    assert secret not in text
    assert "unknownUpstreamField" not in text
    records = json.loads(text)
    assert isinstance(records, list)
    assert len(records) == 2
    assert set(records[0]) == _IDP_FIELDS
    assert records[0]["config"] == {"clientId": "corp-app"}
    assert set(records[1]) == _IDP_FIELDS
    assert records[1]["config"] is None


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3
async def test_the_authenticator_providers_tool_returns_models_and_drops_the_secret_and_the_unknown_field(
    monkeypatch,
):
    upstream = [
        {
            "id": "password",
            "description": "Password form authenticator",
            "displayName": "Password Form",
            "clientSecret": secrets.token_hex(16),
            "upstreamExtension": "not-allowlisted",
        }
    ]
    secret = upstream[0]["clientSecret"]
    fake = SimpleNamespace(
        list_authentication_authenticator_providers=lambda **kwargs: upstream
    )
    mcp = _serve_with(
        register_authentication_tools, mcp_authentication, fake, monkeypatch
    )
    text = await _call_tool(mcp, PROVIDERS_TOOL, {"realm": "master"})
    assert secret not in text
    assert "upstreamExtension" not in text
    providers = json.loads(text)
    assert set(providers[0]) == {"id", "description", "displayName"}


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3
def test_the_served_read_tools_carry_a_closed_output_schema(served):
    for tool_name, model in (
        (GET_TOOL, IdentityProviderInstance),
        (LIST_TOOL, IdentityProviderInstance),
        (PROVIDERS_TOOL, AuthenticatorProvider),
    ):
        tool = served[tool_name]
        assert tool.annotations.read_only_hint is True
        schema = tool.output_schema or {}
        assert schema.get("additionalProperties") is not True
        record_schema = schema
        if "result" in (schema.get("properties") or {}):
            record_schema = schema["properties"]["result"]["items"]
        assert set(record_schema["properties"]) == set(model.model_fields)


# spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3
def test_the_list_output_keeps_the_client_id_the_ingest_edge_reads(served):
    assert set(IdentityProviderConfigView.model_fields) == {"clientId"}
    schema = served[LIST_TOOL].output_schema or {}
    record_schema = schema["properties"]["result"]["items"]
    assert "config" in record_schema["properties"]
