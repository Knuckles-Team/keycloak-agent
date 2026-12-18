# CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares the fleet name once. The manifest, fingerprints and ingest binding carry the same name.

## Technical Context

- **Language/Version**: Python 3.14 (floor 3.12)
- **Primary Dependencies**: scion-sdk, fastmcp
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest; the proof level each row names
- **Target Platform**: Linux containers
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A
- **Constraints**: one tool per API operation; shared capabilities come from the SDK
- **Scale/Scope**: 13 rows

## Constitution Check

- One owner per concept: pass. The connector owns one external system's calls, mappings and tools only.
- Connectors depend on the SDK and are called through arbora: pass.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
pyproject.toml  existing
```

## Phase 0: Research

No unknowns. Each row names the code it touches.

## Phase 1: Design

### Realm entitlement boundary

Realm discovery checks the SDK actor before the Keycloak request. It filters
the returned catalog by the actor's realm grants. A missing resolver or a
malformed catalog refuses the operation. Client-level entitlement work and
the SDK fleet-wide R036 rollup remain separate.

### Client catalog scope

Client discovery first requires an actor's realm entitlement. It then filters
client UUIDs through the SDK's `keycloak-client` capability namespace. An
invalid catalog refuses the operation. Direct client methods and served actor
forwarding remain separate work.

### Adoption of scion-sdk 0.10.0 (CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R004)

- Owner. This repository, the import lines named in `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R004`. The paths belong to scion-sdk.
- Cohesion. The import edits, the pin and the lock change together and sit in one change.
- Dependency direction. The connector imports public modules of the SDK units; no import points to a private module.
- Interface depth. The connector uses the public surface only.
- Special cases. None. Every removed path takes the same replacement, with no alias.
- State. None.
- Environment. None. The pin is package metadata, not environment code.

### Person lifecycle tools (CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006)

- Owner: This repository, rows R006 to R013: the typed user, group, role-mapping and actions-email tools over the admin REST API of the application realm.
- Cohesion: One realm guard (R006) fronts every tool; each tool maps to one admin call and an idempotent read-back.
- Dependency direction: The tools call `Api` methods in `api_client_users.py`; the guard sits in `mcp/_guard.py`; nothing imports upward.
- Interface depth: A caller names a person by email and a group or role by name; ids stay inside the connector.
- Special cases: The administrator-role set is a setting, not code. The realm has no mail transport: a typed refusal, never a silent skip.
- State: None. Every repeat is a no-op that reports `changed: false` or `created: false`.
- Environment: `KEYCLOAK_REALM`, `KEYCLOAK_PRIVILEGED_ROLES`, the actions-email lifespan cap.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply: `ruff-format`, `connector-standard`, `secrets`, `tests-fast`. Each row names its proving test. No suppression and no duplicate implementation.

## Production caller chain

1. `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R001`: the `keycloak-mcp` console script (pyproject.toml, scion_sdk.cli:serve) loads `keycloak_agent:connector` (keycloak_agent/__init__.py) -> keycloak_agent/connector_sources.py (server="keycloak-mcp", served as connector://resources) and the SDK connector_name("keycloak_agent").
2. `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R002`: arbora fleet.call -> `keycloak_agent_realms` tool (keycloak_agent/mcp/mcp_realms.py::register_realms_tools:10) -> keycloak_agent/api/api_client_realms.py::Api.list_realms -> _entitled -> scion_sdk.entitlements.identity_scoped_resources.
3. `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R003`: arbora fleet.call -> `keycloak_agent_clients` tool (keycloak_agent/mcp/mcp_clients.py:14, action list_clients) -> keycloak_agent/api/api_client_clients.py::Api.list_clients -> keycloak_agent/api/api_client_realms.py::_entitled for namespaces realm and keycloak-client.
4. `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` to `R013`: arbora fleet.call -> the typed user, group, role and actions-email tools (`keycloak_agent/mcp/mcp_users.py`, `mcp_groups.py`, `mcp_roles.py`) -> `keycloak_agent/mcp/_guard.py::resolve_realm` -> `keycloak_agent/api/api_client_users.py::Api` -> the admin REST path of the application realm.

## Cross-repo seams

none. The cited owner rows are library capabilities the connector calls in process; spec.md names them.
