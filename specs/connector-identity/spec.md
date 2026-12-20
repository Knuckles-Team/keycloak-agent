# CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY — The connector is filed under its fleet name

Part: conn.security.keycloak-agent — keycloak-agent

Owner: keycloak-agent. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `PIPE-GATES-R010`.

## Purpose and user stories

The engine and arbora list a connector's tools and ingest under its fleet name. This connector's fleet name is `keycloak-mcp`.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## Served tools

The person-lifecycle tools of rows R007 to R013 are served one tool per operation of `keycloak_agent/api/api_client_users.py::Api`, under these served names and with these effects:

| Served tool | Row | Effect |
|---|---|---|
| `keycloak_find_user_by_email` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007` | read |
| `keycloak_ensure_user` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008` | write, gated |
| `keycloak_update_user` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` | write, gated |
| `keycloak_set_user_enabled` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` | write, gated |
| `keycloak_delete_user` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` | write, gated |
| `keycloak_add_user_to_group` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` | write, gated |
| `keycloak_remove_user_from_group` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` | write, gated |
| `keycloak_list_group_members` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` | read |
| `keycloak_list_user_realm_roles` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` | read |
| `keycloak_add_realm_roles_to_user` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` | write, gated |
| `keycloak_remove_realm_roles_from_user` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` | write, gated |
| `keycloak_send_actions_email` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012` | write, gated |
| `keycloak_list_federated_identities` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013` | read |
| `keycloak_logout_user` | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013` | write, gated |

Row R012 names the email tool `keycloak_send_user_actions_email`; the served name is `keycloak_send_actions_email`. Row R013 names the identity tool `keycloak_list_user_federated_identities`; the served name is `keycloak_list_federated_identities`. A gated write declares the destructive effect: the effect is the owner-approval gate until the SDK's `approval_required` lands, and `confirm` and `privileged_confirm` are the second layer — the approval comes from arbora's plan and the owner, never from the flag. Beside them the earlier `keycloak_create_user`, `keycloak_reset_password` and `keycloak_delete_user` writes are served with the same gated effect, and `keycloak_list_users`, `keycloak_get_user` and `keycloak_resolve_group` are served as reads.

## User Scenarios & Testing

### User Story 1 - The connector is filed under its fleet name (Priority: P1)

The engine and arbora list a connector's tools and ingest under its fleet name. This connector's fleet name is `keycloak-mcp`.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R001` (fleet name) is exercised, **Then** every connector name in the package is `keycloak-mcp`.
2. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R002` (realm catalog requires a verified identity) is exercised, **Then** `tests/test_identity_realm_scoping.py` covers real SDK actor scoping, a missing resolver, missing identity and malformed entries. Test: `tests/test_identity_realm_scoping.py::test_real_authenticated_identity_scopes_the_catalog`.
3. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R003` (client catalog auto-load is identity scoped) is exercised, **Then** `tests/test_identity_client_scoping.py` covers actor grants, realm refusal, missing identity and malformed entries. Test: `tests/test_identity_client_scoping.py::test_client_catalog_returns_only_granted_ids`.
4. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` (the identity-provider realm is fixed to the application realm) is exercised, **Then** `tests/test_user_lifecycle_realm_guard.py::test_master_realm_is_refused_before_any_request` passes.
5. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007` (find a person's account by exact email) is exercised, **Then** `tests/test_find_user_by_email.py::test_exact_email_returns_one_user_and_a_prefix_returns_none` passes.
6. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008` (ensure a person's account exists, idempotently) is exercised, **Then** `tests/test_ensure_user.py::test_ensure_twice_creates_one_user_and_reports_created_once` passes.
7. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` (update a user and disable or enable it) is exercised, **Then** `tests/test_update_user.py::test_disable_twice_reports_changed_once_and_keeps_attributes` passes.
8. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` (add a user to a group, remove it, list a group's members) is exercised, **Then** `tests/test_group_membership.py::test_add_and_remove_are_idempotent_and_unknown_group_is_refused` passes.
9. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` (add and remove realm role mappings of a user) is exercised, **Then** `tests/test_user_role_mappings.py::test_privileged_role_is_refused_without_its_own_approval` passes.
10. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012` (send a person a first-login or password-reset link) is exercised, **Then** `tests/test_send_actions_email.py::test_no_link_is_returned_and_missing_mail_transport_is_refused` passes.
11. **Given** the connector is configured, **When** the behaviour of row `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013` (list a user's federated identities and end its sessions) is exercised, **Then** `tests/test_federated_identity_and_logout.py::test_logout_with_no_session_is_a_noop_and_links_carry_no_token` passes.

### Edge Cases

- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R001` is not met, its proving test fails: fleet name.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R002` is not met, its proving test fails: realm catalog requires a verified identity.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R003` is not met, its proving test fails: client catalog auto-load is identity scoped.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006` is not met, its proving test fails: the identity-provider realm is fixed to the application realm.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007` is not met, its proving test fails: find a person's account by exact email.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008` is not met, its proving test fails: ensure a person's account exists, idempotently.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009` is not met, its proving test fails: update a user and disable or enable it.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010` is not met, its proving test fails: add a user to a group, remove it, list a group's members.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011` is not met, its proving test fails: add and remove realm role mappings of a user.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012` is not met, its proving test fails: send a person a first-login or password-reset link.
- If `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013` is not met, its proving test fails: list a user's federated identities and end its sessions.

## Requirements

- **FR-001**: Fleet name. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R001`.
- **FR-002**: Realm catalog requires a verified identity. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R002`.
- **FR-003**: Client catalog auto-load is identity scoped. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R003`.
- **FR-004**: The identity-provider realm is fixed to the application realm. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006`.
- **FR-005**: Find a person's account by exact email. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007`.
- **FR-006**: Ensure a person's account exists, idempotently. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008`.
- **FR-007**: Update a user and disable or enable it. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009`.
- **FR-008**: Add a user to a group, remove it, list a group's members. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010`.
- **FR-009**: Add and remove realm role mappings of a user. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011`.
- **FR-010**: Send a person a first-login or password-reset link. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012`.
- **FR-011**: List a user's federated identities and end its sessions. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013`.

## Success Criteria

- **SC-001**: Every connector name in the package is `keycloak-mcp`. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R001`.
- **SC-002**: `tests/test_identity_realm_scoping.py` covers real SDK actor scoping, a missing resolver, missing identity and malformed entries. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R002`.
- **SC-003**: `tests/test_identity_client_scoping.py` covers actor grants, realm refusal, missing identity and malformed entries. Rows: `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R003`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R003` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |

## Cross-connector use cases

The identity catalog this connector serves — the realms, clients, identity providers and users the verified actor is entitled to — joins the records other fleet connectors serve through the shared application key of the workload-identity link and the shared person key of the identity-alias link. Each competency question joins the catalog with the classes of at least two other fleet connectors.

### CQ-1 Which deployments and stacks run an application whose client this connector's realm-scoped catalog lists?

- Join keys: app:{client} from the Keycloak client id, lower-case (contract workload-identity-link); the container-manager-mcp Deployment and Ingress and the portainer-agent Stack carry the same key in their application label
- OWL: Client hasLinkKey LinkKey; Deployment protectedByApp LinkKey; Stack protectedByApp LinkKey; the derived property protectedByApp joins every workload to the catalog's clients that share the key node
- SHACL: every catalogued client carries at most one hasLinkKey whose key starts with app: and is lower-case
- UQL: SELECT ?w ?c WHERE { ?w core:protectedByApp ?c . ?c a :Client }

### CQ-2 Which workloads run the applications that this realm's identity providers broker?

- Join keys: app:{client} from the brokered identity-provider client id, lower-case (contract workload-identity-link); the container-manager-mcp Deployment and Ingress and the portainer-agent Stack carry the same key in their application label
- OWL: IdentityProvider hasLinkKey LinkKey; Deployment protectedByApp LinkKey; Stack protectedByApp LinkKey; the derived property protectedByApp joins every workload to the brokered applications that share the key node
- SHACL: a brokered identity provider carries exactly one hasLinkKey whose key starts with app: and is lower-case
- UQL: SELECT ?w ?p WHERE { ?p a :IdentityProvider ; :hasLinkKey ?k . ?w core:protectedByApp ?k }

### CQ-3 Which people the catalog lists are the same person as a user or author of another fleet system?

- Join keys: person:{digest} from the lower-cased, trimmed user email, keyed with the tenant pseudonymization key (contract identity-alias-links); microsoft-agent users and github-agent persons carry the same key from their mail address
- OWL: User hasLinkKey LinkKey; Person hasLinkKey LinkKey; aliasOf entails owl:sameAs over the shared key node
- SHACL: a user with no email address carries no hasLinkKey, and no key holds the address itself
- UQL: SELECT ?u ?o WHERE { ?u a :User ; core:aliasOf ?o . ?o a :Person }
