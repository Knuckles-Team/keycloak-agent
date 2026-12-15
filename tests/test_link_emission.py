"""Clients, identity providers and users join the fleet link contracts (CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005, R006)."""

from __future__ import annotations

import pytest
from scion_sdk import privacy_reference
from scion_sdk.ingest import load_declaration
from scion_sdk.links import get_contract, normalize_key

from tests.link_support import sync_source

PACKAGE = "keycloak_agent"
APP = "workload-identity-link"
PERSON = "identity-alias-links"
REALMS = [{"realm": "master"}]


def _link_keys(changes) -> dict[str, dict]:
    return {e.id: e.properties for e in changes.entities if e.node_type == "LinkKey"}


def _links(changes) -> set[tuple[str, str]]:
    return {
        (r.source.id, r.target)
        for r in changes.relationships
        if r.relationship == "hasLinkKey"
    }


@pytest.fixture
def tenant_key(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv(
        "LINK_EMISSION_TEST_KEY", "keycloak-test-tenant-key-0123456789abcdef"
    )
    monkeypatch.setenv(
        "PERSISTENCE_IDENTITY_HMAC_KEY_REF", "env://LINK_EMISSION_TEST_KEY"
    )
    privacy_reference._reference_key.cache_clear()
    yield
    privacy_reference._reference_key.cache_clear()


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005")
def test_the_client_and_identity_provider_sources_declare_anchor_edges() -> None:
    declaration = load_declaration(PACKAGE)
    for source_id, record_type, field in (
        ("keycloak-clients", "Client", "clientId"),
        ("keycloak-identity-providers", "IdentityProvider", "config.clientId"),
    ):
        spec = declaration.source(source_id)
        assert spec is not None and spec.record_type == record_type
        (edge,) = spec.edges
        assert (edge.contract, edge.role) == (APP, "anchor")
        assert (edge.relationship, edge.target_field) == ("hasLinkKey", field)


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005")
async def test_a_client_mints_the_shared_app_key_through_the_contract() -> None:
    contract = get_contract(APP)
    clients = [
        {"id": "c-1", "clientId": "Billing-App"},
        {"id": "c-2", "clientId": "payroll"},
    ]
    report, batches = await sync_source(
        PACKAGE, "keycloak-clients", clients, parents={"keycloak-realms": REALMS}
    )
    assert report.state == "completed" and report.link_refusals == 0
    (changes,) = batches
    expected = {c["id"]: normalize_key(contract, c["clientId"]) for c in clients}
    assert expected == {"c-1": "app:billing-app", "c-2": "app:payroll"}
    assert _link_keys(changes) == {
        f"linkkey:{APP}:{key}": {"contract": APP, "key": key}
        for key in expected.values()
    }
    assert _links(changes) == {
        (cid, f"linkkey:{APP}:{key}") for cid, key in expected.items()
    }

    providers = [
        {"internalId": "p-1", "alias": "corp", "config": {"clientId": "Corp-Sso"}}
    ]
    report, batches = await sync_source(
        PACKAGE,
        "keycloak-identity-providers",
        providers,
        parents={"keycloak-realms": REALMS},
    )
    assert report.state == "completed" and report.link_refusals == 0
    (changes,) = batches
    assert _links(changes) == {("p-1", f"linkkey:{APP}:app:corp-sso")}


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005")
async def test_an_unusable_client_id_is_refused_for_that_edge_not_the_run() -> None:
    clients = [
        {"id": "c-1", "clientId": "bad id!"},
        {"id": "c-2", "clientId": "ok-app"},
    ]
    report, batches = await sync_source(
        PACKAGE, "keycloak-clients", clients, parents={"keycloak-realms": REALMS}
    )
    assert report.state == "completed" and report.submitted == 2
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code, sample.contract) == (
        "c-1",
        "LINK_KEY_INVALID",
        APP,
    )
    (changes,) = batches
    assert set(_link_keys(changes)) == {f"linkkey:{APP}:app:ok-app"}


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006")
def test_the_user_source_declares_a_peer_edge_of_the_contract() -> None:
    spec = load_declaration(PACKAGE).source("keycloak-users")
    assert spec is not None and spec.record_type == "User"
    (edge,) = spec.edges
    assert (edge.contract, edge.role) == (PERSON, "peer")
    assert (edge.relationship, edge.target_field) == ("hasLinkKey", "email")


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006")
async def test_a_user_mints_the_shared_person_key_through_the_contract(
    tenant_key,
) -> None:
    contract = get_contract(PERSON)
    users = [
        {"id": "u-1", "email": "  Ada@Example.com "},
        {"id": "u-2", "email": "ada@example.com"},
        {"id": "u-3"},
    ]
    report, batches = await sync_source(
        PACKAGE, "keycloak-users", users, parents={"keycloak-realms": REALMS}
    )
    assert report.state == "completed" and report.link_refusals == 0
    (changes,) = batches
    key = normalize_key(contract, "ada@example.com")
    assert normalize_key(contract, "  Ada@Example.com ") == key
    assert key.startswith("person:") and "ada" not in key
    assert _link_keys(changes) == {
        f"linkkey:{PERSON}:{key}": {"contract": PERSON, "key": key}
    }
    # Both spellings reach one node; a user with no address emits no key.
    assert _links(changes) == {
        ("u-1", f"linkkey:{PERSON}:{key}"),
        ("u-2", f"linkkey:{PERSON}:{key}"),
    }


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006")
async def test_an_unusable_email_is_refused_for_that_edge_not_the_run(
    tenant_key,
) -> None:
    users = [
        {"id": "u-1", "email": "not an address"},
        {"id": "u-2", "email": "bob@example.com"},
    ]
    report, batches = await sync_source(
        PACKAGE, "keycloak-users", users, parents={"keycloak-realms": REALMS}
    )
    assert report.state == "completed" and report.submitted == 2
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code, sample.contract) == (
        "u-1",
        "LINK_KEY_INVALID",
        PERSON,
    )
    (changes,) = batches
    assert {rid for rid, _ in _links(changes)} == {"u-2"}


@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005")
@pytest.mark.spec("CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006")
async def test_the_served_resources_declaration_carries_the_edges_end_to_end() -> None:
    import json

    from fastmcp import Client
    from scion_sdk.connector import build_server
    from scion_sdk.manifest.sources import IngestSourceDeclaration

    server = build_server(
        PACKAGE, command_args=["--transport", "stdio", "--auth-type", "none"]
    )[1]
    async with Client(server) as client:
        served = await client.read_resource("connector://resources")
    declaration = IngestSourceDeclaration.model_validate(json.loads(served[0].text))
    edges = {
        s.source_id: [(e.contract, e.role) for e in s.edges]
        for s in declaration.sources
    }
    assert edges["keycloak-clients"] == [(APP, "anchor")]
    assert edges["keycloak-identity-providers"] == [(APP, "anchor")]
    assert edges["keycloak-users"] == [(PERSON, "peer")]
