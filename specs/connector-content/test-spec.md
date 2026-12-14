# CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py` | The listings include the packaged skills, ontology and prompts. |
| T-002 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002` | `tests/test_tool_action_names.py` | Every advertised action resolves to a client method. |
| T-003 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R003` | `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` | The served Turtle declares none of the listed core terms. |
| T-004 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1` | `tests/test_secret_bearing_redaction.py` | The client-secret outputs and the client representations are redacted by default; the secret field holds the shared SDK redaction marker. |
| T-005 | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2` | `tests/test_secret_bearing_redaction.py` | The reset refuses without `confirm=true` and makes no admin call; no error carries password material. |

## Row test entries

- `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004` | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
