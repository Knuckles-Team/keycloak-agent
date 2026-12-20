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

### User Story 5 - IdP and authenticator-provider reads return named allowlist models (Priority: P1)

The fleet operator and the engine rely on the connector never serving identity-provider configuration that could hold a credential. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** `tests/test_idp_read_allowlist_models.py::test_the_served_read_tools_carry_a_closed_output_schema` runs, **Then** the three config-bearing read tools serve a closed output schema of their named allowlist models.

### Edge Cases

- If `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1` is not met, its proving test fails: secret-bearing outputs are redacted by default.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2` is not met, its proving test fails: password reset refuses without confirmation.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3` is not met, its proving test fails: the config-bearing reads serve a closed named model and no unlisted field reaches a caller.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4` is not met, its proving test fails: a write tool is served without its declared destructive effect, or the served surface and the effect table diverge.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.5` is not met, its proving test fails: the client-secret endpoint read is not an explicit marker-only read.

## Requirements

- **FR-001**: Default content. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001`.
- **FR-002**: The pack extends only the core ontology. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R003`.
- **FR-003**: Secret-bearing tool outputs are redacted by default. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1`.
- **FR-004**: Password reset requires explicit confirmation. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2`.
- **FR-005**: IdP and authenticator-provider reads return named allowlist models. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3`.
- **FR-006**: Every write tool is served destructive and explicitly declared through one verb-keyed mechanism, and the served surface matches the explicit effect table. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4`.
- **FR-007**: The client-secret endpoint read is an explicit marker-only read. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.5`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001`.
- **SC-002**: The served Turtle declares none of the listed core terms. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R003`.
- **SC-003**: The client-secret value never appears in a tool result, error or log; every secret-bearing field holds the shared SDK redaction marker. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1`.
- **SC-004**: `keycloak_reset_password` without `confirm=true` returns `confirmation_required` and makes no admin call. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2`.
- **SC-005**: The IdP clientSecret and every unlisted config key appear in no served read result; each config-bearing read serves a closed output schema of its named allowlist model. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3`.
- **SC-006**: Every served write tool carries `destructive_hint: True` and an explicit `@destructive_operation` declaration; every served read tool carries `read_only_hint: True`; the effect table and the served surface match in both directions. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4`.
- **SC-007**: `keycloak_get_client_secret` is served read-only and its result carries the shared SDK redaction marker in the secret-named field, never a run-time-minted credential-shaped value. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.5`.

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
| FR-005 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.5` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |

## Cross-connector use cases

Keycloak clients, identity providers and users join the records other fleet connectors serve through the shared application key of the workload-identity link and the shared person key of the identity-alias link. Each competency question joins them with the classes of at least two other fleet connectors.

### CQ-1 Which deployments and stacks run an application that a Keycloak client protects?

- Join keys: app:{client} from the Keycloak client id, lower-case (contract workload-identity-link); the container-manager-mcp Deployment and Ingress and the portainer-agent Stack carry the same key in their application label
- OWL: Client hasLinkKey LinkKey; Deployment protectedByApp LinkKey; Stack protectedByApp LinkKey; the derived property protectedByApp joins every workload to the clients that share the key node
- SHACL: every client record carries at most one hasLinkKey whose key starts with app: and is lower-case
- UQL: SELECT ?w ?c WHERE { ?w core:protectedByApp ?c . ?c a :Client }

### CQ-2 Which applications are protected by both a Keycloak client and an Okta application, and by which workloads?

- Join keys: app:{client} from the Keycloak client id and the identity provider client id, and from the okta-agent application id (contract workload-identity-link)
- OWL: Client hasLinkKey LinkKey; IdentityProvider hasLinkKey LinkKey; IdentityApp hasLinkKey LinkKey; Deployment protectedByApp LinkKey; protectedByApp is derived over the shared key node
- SHACL: two records with the same key node name the same lower-case application id
- UQL: SELECT ?c ?a ?w WHERE { ?c a :Client ; core:protectedByApp ?a . ?a a :IdentityApp . ?w core:protectedByApp ?c }

### CQ-3 Which Keycloak users are the same person as a Microsoft user or a GitHub author?

- Join keys: person:{digest} from the lower-cased, trimmed user email, keyed with the tenant pseudonymization key (contract identity-alias-links); microsoft-agent users and github-agent persons carry the same key from their mail address
- OWL: User hasLinkKey LinkKey; Person hasLinkKey LinkKey; aliasOf entails owl:sameAs over the shared key node
- SHACL: a user with no email address carries no hasLinkKey, and no key holds the address itself
- UQL: SELECT ?u ?o WHERE { ?u a :User ; core:aliasOf ?o . ?o a :Person }
