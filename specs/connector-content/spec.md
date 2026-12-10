# CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.security.keycloak-agent — keycloak-agent

Owner: keycloak-agent. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `keycloak-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `keycloak-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### User Story 2 - The pack extends only the core ontology (Priority: P1)

The fleet operator and the engine rely on this behaviour of ``: its pack adds terms under the core ontology and declares no second copy of a core term. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `` connector built from the default branch, **When** `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` runs, **Then** the served Turtle declares none of the listed core terms.

### User Story 3 - Secret-bearing tool outputs are redacted by default (Priority: P1)

The fleet operator and the engine rely on the connector never placing a client-secret value in agent context, an error or a log. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** `tests/test_secret_bearing_redaction.py::test_get_client_secret_output_is_redacted_by_default` runs, **Then** the client-secret value never appears in the result and the secret field holds the shared SDK redaction marker.

### User Story 4 - Password reset requires explicit confirmation (Priority: P1)

The fleet operator must agree explicitly before a user password is reset. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** `tests/test_secret_bearing_redaction.py::test_reset_password_without_confirmation_refuses` runs, **Then** the tool returns the `confirmation_required` refusal and makes no admin call.

### Edge Cases

- If `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1` is not met, its proving test fails: secret-bearing outputs are redacted by default.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2` is not met, its proving test fails: password reset refuses without confirmation.

## Requirements

- **FR-001**: Default content. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001`.
- **FR-002**: The pack extends only the core ontology. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R003`.
- **FR-003**: Secret-bearing tool outputs are redacted by default. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1`.
- **FR-004**: Password reset requires explicit confirmation. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001`.
- **SC-002**: The served Turtle declares none of the listed core terms. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R003`.
- **SC-003**: The client-secret value never appears in a tool result, error or log; every secret-bearing field holds the shared SDK redaction marker. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1`.
- **SC-004**: `keycloak_reset_password` without `confirm=true` returns `confirmation_required` and makes no admin call. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R003` | plan.md Production caller chain | T-003 | tests/test_ontology_extends_core.py::test_pack_declares_no_core_term |
| FR-003 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2` | plan.md Production caller chain | T-005 | tests/test_secret_bearing_redaction.py::test_reset_password_without_confirmation_refuses |
