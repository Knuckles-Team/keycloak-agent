# CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R001` | `tests/test_fleet_name.py::test_connector_name_is_the_fleet_name` | Every connector name in the package is `keycloak-mcp`. |
| T-002 | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R002` | `tests/test_identity_realm_scoping.py` | Only entitled realms are returned; missing authority and malformed catalogs refuse. |
| T-003 | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R003` | `tests/test_identity_client_scoping.py` | The catalog returns only actor-granted client UUIDs in an entitled realm. |

## Adoption of scion-sdk 0.10.0 (`CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R004`)

| Requirement | Test | Observation |
|---|---|---|
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R004` | `tests/test_scion_sdk_0_10_imports.py::test_every_scion_sdk_import_resolves_on_the_pinned_release` | Every `scion_sdk` import resolves on the pinned release; a removed path fails the test. |

## Row test entries

- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R005`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R005` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R005` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
