from keycloak_agent.api._effects import declare_write_effects
from keycloak_agent.api.api_client_base import ApiClientBase
from keycloak_agent.api.api_client_clients import Api as ApiClients
from keycloak_agent.api.api_client_realms import Api as ApiRealms
from keycloak_agent.api.api_client_users import Api as ApiUsers

__all__ = ["ApiClientBase", "ApiRealms", "ApiUsers", "ApiClients"]

# Row CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4: the one declared
# mechanism — every Api method whose own verb is a write verb carries the
# destructive declaration before any tool is served.
declare_write_effects()
