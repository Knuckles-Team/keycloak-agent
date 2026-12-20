# CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares `keycloak-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `keycloak_agent` from it.

## Technical Context

- **Language/Version**: Python 3.14 (floor 3.12)
- **Primary Dependencies**: scion-sdk, fastmcp
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest; the proof level each row names
- **Target Platform**: Linux containers
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A
- **Constraints**: one tool per API operation; shared capabilities come from the SDK
- **Scale/Scope**: 1 rows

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

The rows are delivered in place; the design is the caller chain below.

For the secret-bearing rows R002.1 and R002.2:

1. **Owner.** keycloak-agent owns the redaction of its tool results; the shared SDK owns the redaction capability and the serve middleware.
2. **Cohesion.** The two redaction helpers live beside the API client modules that return remote replies; the refusal constant lives beside `reset_password`.
3. **Dependency direction.** The connector modules import the SDK redaction capability; the SDK imports nothing from the connector. No cycle.
4. **Interface depth.** Two module functions in keycloak_agent/api/_secrets.py, `redact_client_secret` and `redact_representation`; call sites: keycloak_agent/api/api_client_clients.py and keycloak_agent/api/api_client_users.py.
5. **Special cases.** A missing or empty secret field passes through unchanged; redaction is then a no-op.
6. **State.** None; the rows add no lifecycle.
7. **Environment.** None; no deployment-varying value.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply: `ruff-format`, `connector-standard`, `secrets`, `tests-fast`. Each row names its proving test. No suppression and no duplicate implementation.

## Production caller chain

1. `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001`: the `keycloak-mcp` console script (pyproject.toml) loads the `scion_sdk.connector` entry point `keycloak_agent:connector` -> keycloak_agent/__init__.py::connector (a Connector with no content= argument) -> the SDK default content registration serves skill://, ontology:// and prompts.
2. `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R003`: the ontology loader reads `keycloak_agent/ontology/` at server start; the engine imports the served pack and finds no redeclared core term.
3. `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1`: the `keycloak-mcp` console script (pyproject.toml) loads the entry point -> the SDK registers the client operation tools of keycloak_agent/api/api_client_clients.py::Api -> keycloak_agent/api/_secrets.py -> the shared SDK redaction capability.
4. `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2`: the same entry point registers the operation tool `keycloak_reset_password` from keycloak_agent/api/api_client_users.py::Api.reset_password -> the confirmation refusal or the admin PUT.
5. `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3`: the same entry point registers the connector tools of keycloak_agent/mcp/mcp_idps.py and keycloak_agent/mcp/mcp_authentication.py -> each config-bearing read projects the upstream reply into a named allowlist model of keycloak_agent/models.py -> the closed served output schema.
6. `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4`: the same entry point loads the SDK server -> keycloak_agent/api/__init__.py calls keycloak_agent/api/_effects.py::declare_write_effects -> every Api method whose own declared verb is POST, PUT, PATCH or DELETE carries `scion_sdk.mcp.destructive.destructive_operation` -> the SDK's `register_method_tools` serves each marked method destructive with its per-call confirmation gate; the hand-written registrars of keycloak_agent/mcp/*.py carry the declaration on their served tool functions; `tests/test_served_tool_effects.py` enumerates the whole served surface against the explicit effect table.
7. `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.5`: the same entry point registers the operation tool `keycloak_get_client_secret` -> keycloak_agent/api/api_client_clients.py::Api.get_client_secret -> keycloak_agent/api/_secrets.py::redact_client_secret -> the shared SDK redaction capability; the served annotation stays read-only and the enumeration test names the tool explicitly.

## Cross-repo seams

| Seam | Contract document | Counterpart |
|---|---|---|
| `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004` reads the served surface through the package aggregator | contracts/surface-aggregator-read.md | the in-process reader of the served surface |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005` emits the workload-identity-link key from the identity-provider record | contracts/workload-identity-link.md | scion-sdk SCION-SOURCE-INGEST-R926.18 |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006` emits the identity-alias peer key from the user record | contracts/identity-alias-links.md | scion-sdk SCION-SOURCE-INGEST-R926.13 |
