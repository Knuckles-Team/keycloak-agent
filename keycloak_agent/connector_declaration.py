"""What Keycloak provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
The ``PROFILE`` block is what the README and the connector page are rendered from.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    CapabilityClaim,
    ConnectorDeclaration,
    DashboardCard,
)

from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Manage a Keycloak server: realms, users, clients, groups, roles, identity providers "
        "and sign-in flows, with destructive calls refused until you confirm them."
    ),
    asks=(
        "Which realms can I see, and how many users does the staging realm have?",
        "Create a client called reporting-app in the staging realm and give me its secret.",
        "Reset the password of user jsmith in the staging realm.",
    ),
    example=ProfileExample(
        tool="keycloak_list_realms",
        arguments={},
        text="Returns the realms you are allowed to see; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Realms",
            can_do="List, read, create and delete realms.",
            tools=("keycloak_list_realms", "keycloak_get_realm", "keycloak_create_realm", "keycloak_delete_realm"),
        ),
        ProfilePurpose(
            purpose="Users",
            can_do="List, read, create and delete users, reset a password and see the groups of a user.",
            tools=(
                "keycloak_list_users",
                "keycloak_get_user",
                "keycloak_create_user",
                "keycloak_delete_user",
                "keycloak_reset_password",
                "keycloak_agent_users_*",
            ),
        ),
        ProfilePurpose(
            purpose="Clients",
            can_do="List, find, read, create and delete the clients of a realm.",
            tools=(
                "keycloak_list_clients",
                "keycloak_find_client_by_client_id",
                "keycloak_get_client",
                "keycloak_create_client",
                "keycloak_delete_client",
            ),
        ),
        ProfilePurpose(
            purpose="Client secrets",
            can_do="Read a client secret or rotate it.",
            tools=("keycloak_get_client_secret", "keycloak_regenerate_client_secret*"),
        ),
        ProfilePurpose(
            purpose="Groups",
            can_do="List, read, create and delete groups.",
            tools=("keycloak_agent_groups_*",),
        ),
        ProfilePurpose(
            purpose="Roles",
            can_do="List, read, create and delete realm and client roles.",
            tools=("keycloak_agent_roles_*",),
        ),
        ProfilePurpose(
            purpose="Identity providers",
            can_do="List, read, create and delete the identity providers users can sign in with.",
            tools=("keycloak_agent_idps_*",),
        ),
        ProfilePurpose(
            purpose="Authentication flows",
            can_do="List, read, create and delete sign-in flows and list the authenticator providers.",
            tools=("keycloak_agent_authentication_*",),
        ),
        ProfilePurpose(
            purpose="Organizations",
            can_do="List, read, create and delete organizations.",
            tools=("keycloak_agent_organizations_*",),
        ),
        ProfilePurpose(
            purpose="Components",
            can_do="List, read, create and delete realm components such as key providers and user storage.",
            tools=("keycloak_agent_components_*",),
        ),
        ProfilePurpose(
            purpose="Brute-force protection",
            can_do="Clear the login failures of all users, which releases users that were temporarily locked.",
            tools=("keycloak_agent_attack_detection_*",),
        ),
        ProfilePurpose(
            purpose="Admin API reference",
            can_do="List and search the Keycloak admin calls this connector can make and read the details of one.",
            tools=("keycloak_agent_info_*",),
        ),
        ProfilePurpose(
            purpose="Knowledge graph",
            can_do="Load realms, users, clients and groups into the knowledge graph as typed nodes.",
            tools=("keycloak_ingest_*",),
        ),
    ),
    settings=(
        ProfileSetting(
            name="KEYCLOAK_URL",
            required=True,
            meaning="The address of your Keycloak server.",
            example="https://keycloak.example.com",
        ),
        ProfileSetting(
            name="KEYCLOAK_CLIENT_ID",
            required=True,
            meaning="The service-account client the connector signs in as.",
            example="admin-connector",
        ),
        ProfileSetting(
            name="KEYCLOAK_CLIENT_SECRET",
            required=True,
            meaning="The secret of that client.",
            example="your-client-secret",
        ),
        ProfileSetting(
            name="KEYCLOAK_REALM",
            required=False,
            meaning="The realm the connector signs in to; defaults to master.",
        ),
        ProfileSetting(
            name="KEYCLOAK_TOKEN",
            required=False,
            meaning="A ready-made admin token, instead of a client id and secret.",
        ),
        ProfileSetting(
            name="KEYCLOAK_AGENT_USERNAME",
            required=False,
            meaning="Admin user name, to sign in with a user instead of a client.",
        ),
        ProfileSetting(
            name="KEYCLOAK_AGENT_PASSWORD",
            required=False,
            meaning="Password of that admin user.",
        ),
    ),
)

DECLARATION = ConnectorDeclaration(
    title="Keycloak",
    capabilities=(
        CapabilityClaim(id="identity", tool="keycloak_get_user"),
    ),
    dashboard=DashboardCard(widget_type="keycloak", name="Keycloak", category="Security", icon="lock", env_prefix="KEYCLOAK"),
    profile=PROFILE,
)
