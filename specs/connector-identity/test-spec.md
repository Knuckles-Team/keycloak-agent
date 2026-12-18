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

- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R005`: `tests/test_scion_0_17.py::test_the_scion_sdk_0_17_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.17.1,<0.18, reads uv.lock for a resolved 0.17.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R005` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R005` (the bound test fails when a pin leaves the 0.17 line or the lock resolves another line) |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: an outage of the identity provider surfaces as the SDK upstream refusal; the row adds no dependency | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: the SDK request timeout bounds every call; no list is unbounded | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: the tools are additive; a rollback removes them and leaves every account untouched |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007` | n/a: an outage of the identity provider surfaces as the SDK upstream refusal; the row adds no dependency | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007` | n/a: the SDK request timeout bounds every call; no list is unbounded | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: the tools are additive; a rollback removes them and leaves every account untouched |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008` | n/a: an outage of the identity provider surfaces as the SDK upstream refusal; the row adds no dependency | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008` | n/a: the SDK request timeout bounds every call; no list is unbounded | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: the tools are additive; a rollback removes them and leaves every account untouched |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` | n/a: an outage of the identity provider surfaces as the SDK upstream refusal; the row adds no dependency | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` | n/a: the SDK request timeout bounds every call; no list is unbounded | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: the tools are additive; a rollback removes them and leaves every account untouched |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` | n/a: an outage of the identity provider surfaces as the SDK upstream refusal; the row adds no dependency | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` | n/a: the SDK request timeout bounds every call; no list is unbounded | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: the tools are additive; a rollback removes them and leaves every account untouched |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` | n/a: an outage of the identity provider surfaces as the SDK upstream refusal; the row adds no dependency | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` | n/a: the SDK request timeout bounds every call; no list is unbounded | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: the tools are additive; a rollback removes them and leaves every account untouched |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012` | n/a: an outage of the identity provider surfaces as the SDK upstream refusal; the row adds no dependency | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012` | n/a: the SDK request timeout bounds every call; no list is unbounded | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: the tools are additive; a rollback removes them and leaves every account untouched |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013` | n/a: an outage of the identity provider surfaces as the SDK upstream refusal; the row adds no dependency | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013` | n/a: the SDK request timeout bounds every call; no list is unbounded | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` | n/a: the tools are additive; a rollback removes them and leaves every account untouched |

## Person lifecycle rows

- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006`: `tests/test_user_lifecycle_realm_guard.py::test_master_realm_is_refused_before_any_request` (planned) — The identity-provider realm is fixed to the application realm.
- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007`: `tests/test_find_user_by_email.py::test_exact_email_returns_one_user_and_a_prefix_returns_none` (planned) — Find a person's account by exact email.
- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008`: `tests/test_ensure_user.py::test_ensure_twice_creates_one_user_and_reports_created_once` (planned) — Ensure a person's account exists, idempotently.
- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009`: `tests/test_update_user.py::test_disable_twice_reports_changed_once_and_keeps_attributes` (planned) — Update a user and disable or enable it.
- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010`: `tests/test_group_membership.py::test_add_and_remove_are_idempotent_and_unknown_group_is_refused` (planned) — Add a user to a group, remove it, list a group's members.
- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011`: `tests/test_user_role_mappings.py::test_privileged_role_is_refused_without_its_own_approval` (planned) — Add and remove realm role mappings of a user.
- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012`: `tests/test_send_actions_email.py::test_no_link_is_returned_and_missing_mail_transport_is_refused` (planned) — Send a person a first-login or password-reset link.
- `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013`: `tests/test_federated_identity_and_logout.py::test_logout_with_no_session_is_a_noop_and_links_carry_no_token` (planned) — List a user's federated identities and end its sessions.
