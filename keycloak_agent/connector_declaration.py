"""What Keycloak provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    CapabilityClaim,
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration(
    title="Keycloak",
    capabilities=(
        CapabilityClaim(id="identity", tool="keycloak_get_user"),
    ),
    dashboard=DashboardCard(widget_type="keycloak", name="Keycloak", category="Security", icon="lock", env_prefix="KEYCLOAK"),
)
