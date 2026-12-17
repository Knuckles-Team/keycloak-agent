# Keycloak

[Pages](https://knuckles-team.github.io/keycloak-agent/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=keycloak-agent) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/keycloak-agent)](https://pypi.org/project/keycloak-agent/) [![License](https://img.shields.io/pypi/l/keycloak-agent)](LICENSE) [![CI](https://github.com/Knuckles-Team/keycloak-agent/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/keycloak-agent/actions/workflows/connector.yml)

Manage a Keycloak server: realms, users, clients, groups, roles, identity providers and sign-in flows, with destructive calls refused until you confirm them.

## What you can ask

- Which realms can I see, and how many users does the staging realm have?
- Create a client called reporting-app in the staging realm and give me its secret.
- Reset the password of user jsmith in the staging realm.

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Keycloak tools")`. Arbora serves this connector as the fleet server `keycloak-agent`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `keycloak-agent`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install keycloak-agent
KEYCLOAK_URL=https://keycloak.example.com KEYCLOAK_CLIENT_ID=admin-connector KEYCLOAK_CLIENT_SECRET=your-client-secret keycloak-agent --transport stdio
```

## Example

Returns the realms you are allowed to see; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "keycloak-agent",
        "tool": "keycloak_list_realms",
        "arguments": {},
    },
)
```

## Tools by purpose

52 tools; 26 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Realms | List, read, create and delete realms. | `keycloak_create_realm`, `keycloak_delete_realm` |
| Users | List, read, create and delete users, reset a password and see the groups of a user. | `keycloak_create_user`, `keycloak_delete_user`, `keycloak_reset_password` |
| Clients | List, find, read, create and delete the clients of a realm. | `keycloak_create_client`, `keycloak_delete_client` |
| Client secrets | Read a client secret or rotate it. | `keycloak_regenerate_client_secret`, `keycloak_regenerate_client_secret_by_client_id` |
| Groups | List, read, create and delete groups. | `keycloak_agent_groups_create_groups`, `keycloak_agent_groups_delete_groups_by_group_id` |
| Roles | List, read, create and delete realm and client roles. | `keycloak_agent_roles_create_roles`, `keycloak_agent_roles_delete_roles_by_role_name` |
| Identity providers | List, read, create and delete the identity providers users can sign in with. | `keycloak_agent_idps_create_identity_provider_instances`, `keycloak_agent_idps_delete_identity_provider_instances_by_alias` |
| Authentication flows | List, read, create and delete sign-in flows and list the authenticator providers. | `keycloak_agent_authentication_create_authentication_flows`, `keycloak_agent_authentication_delete_authentication_flows_by_id` |
| Organizations | List, read, create and delete organizations. | `keycloak_agent_organizations_create_organizations`, `keycloak_agent_organizations_delete_organizations_by_org_id` |
| Components | List, read, create and delete realm components such as key providers and user storage. | `keycloak_agent_components_create_components`, `keycloak_agent_components_delete_components_by_id` |
| Brute-force protection | Clear the login failures of all users, which releases users that were temporarily locked. | `keycloak_agent_attack_detection_delete_attack_detection_brute_force_users` |
| Admin API reference | List and search the Keycloak admin calls this connector can make and read the details of one. | none |
| Knowledge graph | Load realms, users, clients and groups into the knowledge graph as typed nodes. | `keycloak_ingest_clients`, `keycloak_ingest_groups`, `keycloak_ingest_realms`, `keycloak_ingest_users` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `KEYCLOAK_URL` | yes | The address of your Keycloak server. |
| `KEYCLOAK_CLIENT_ID` | yes | The service-account client the connector signs in as. |
| `KEYCLOAK_CLIENT_SECRET` | yes | The secret of that client. |
| `KEYCLOAK_REALM` | no | The realm the connector signs in to; defaults to master. |
| `KEYCLOAK_TOKEN` | no | A ready-made admin token, instead of a client id and secret. |
| `KEYCLOAK_AGENT_USERNAME` | no | Admin user name, to sign in with a user instead of a client. |
| `KEYCLOAK_AGENT_PASSWORD` | no | Password of that admin user. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
