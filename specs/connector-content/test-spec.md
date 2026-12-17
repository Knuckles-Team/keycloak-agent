# CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py` | The listings include the packaged skills, ontology and prompts. |
| T-002 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002` | `tests/test_tool_action_names.py` | Every advertised action resolves to a client method. |
| T-003 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R003` | `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` | The served Turtle declares none of the listed core terms. |
| T-004 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1` | `tests/test_secret_bearing_redaction.py` | The client-secret outputs and the client representations are redacted by default; the secret field holds the shared SDK redaction marker. |
| T-005 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2` | `tests/test_secret_bearing_redaction.py` | The reset refuses without `confirm=true` and makes no admin call; no error carries password material. |
| T-006 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R007` | `tests/test_agent_rows.py` | The prompt `keycloak-mcp-identity-administrator` has exactly one row and the row names only tools the prompt holds. |
| T-007 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R008` | `tests/test_agent_rows.py` | The prompt `keycloak-mcp-operator` has exactly one row and the row names only tools the prompt holds. |
| T-008 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R009` | `tests/test_agent_rows.py` | The prompt `keycloak-mcp-realm-administrator` has exactly one row and the row names only tools the prompt holds. |
| T-009 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R010` | `tests/test_agent_rows.py` | The prompt `keycloak-mcp-sso-integrator` has exactly one row and the row names only tools the prompt holds. |
| T-010 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R011` | `tests/test_connector_declaration.py::test_the_declaration_names_only_what_the_connector_serves` | Test: every named tool and parameter is served. |

## Row test entries

- `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005`: `tests/test_link_emission.py::test_a_client_mints_the_shared_app_key_through_the_contract` runs the real declaration through the SDK sync runner over recorded records and asserts the relationship, the key node and its contract-normalized key; `test_the_client_and_identity_provider_sources_declare_anchor_edges` asserts the declared edges and `test_an_unusable_client_id_is_refused_for_that_edge_not_the_run` asserts the per-edge refusal with the run completed.
- `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006`: `tests/test_link_emission.py::test_a_user_mints_the_shared_person_key_through_the_contract` runs the real declaration through the SDK sync runner over recorded records and asserts the relationship, the key node and its contract-normalized key; `test_the_user_source_declares_a_peer_edge_of_the_contract` asserts the declared edges and `test_an_unusable_email_is_refused_for_that_edge_not_the_run` asserts the per-edge refusal with the run completed.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004` | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005` | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005` (a field that is no usable key is refused for that edge, the run completes) | n/a: the key is read from the record already fetched | n/a: the key node id is a pure function of the contract and the key | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005` (the other records and edges of the batch are kept) | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005` (a replay mints the same key node id) | n/a: no call beyond the existing source sync | n/a: no credential is added; the edge reads the record the existing tool returns | n/a: the contract ships with the pinned SDK line, a hard cutover |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006` | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006` (a field that is no usable key is refused for that edge, the run completes) | n/a: the key is read from the record already fetched | n/a: the key node id is a pure function of the contract and the key | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006` (the other records and edges of the batch are kept) | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006` (a replay mints the same key node id) | n/a: no call beyond the existing source sync | n/a: no credential is added; the edge reads the record the existing tool returns | n/a: the contract ships with the pinned SDK line, a hard cutover |
| `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R007` | n/a: the declaration is authored code | n/a: it needs only the SDK | n/a: read once at start | n/a: built whole | n/a: deterministic | n/a: bounded | n/a: it gates certification only | n/a: older SDKs never import the module |
