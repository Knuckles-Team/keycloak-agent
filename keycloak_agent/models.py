from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class StandardResponse(BaseModel):
    status: int = Field(default=200, description="HTTP status code")
    message: str = Field(default="Success", description="Status message")
    data: Any | None = Field(default=None, description="Response payload")
    error: str | None = Field(default=None, description="Error message if failed")


class IdentityProviderConfigView(BaseModel):
    """The one config fact the connector's consumers read, and nothing else.

    The ``keycloak-identity-providers`` ingest source anchors the
    workload-identity link on ``config.clientId`` (row
    CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005). The view is an allowlist of
    that one non-secret field: every other config key — the IdP
    ``clientSecret`` included — is dropped at validation, never passed
    through.
    """

    model_config = ConfigDict(extra="ignore")

    clientId: str | None = Field(
        default=None, description="The client id the provider is configured with."
    )


class IdentityProviderInstance(BaseModel):
    """The allowlisted non-secret facts of one identity provider instance.

    The served read tools project the upstream representation into this
    model, so the served output schema is closed and no unlisted config key
    — the clientSecret included — reaches the caller.
    """

    model_config = ConfigDict(extra="ignore")

    alias: str | None = Field(default=None, description="The provider alias.")
    displayName: str | None = Field(
        default=None, description="The display name shown on the login page."
    )
    internalId: str | None = Field(default=None, description="The internal id.")
    providerId: str | None = Field(default=None, description="The provider id.")
    enabled: bool | None = Field(default=None, description="Whether it is enabled.")
    trustEmail: bool | None = Field(
        default=None, description="Whether the email is trusted."
    )
    linkOnly: bool | None = Field(
        default=None, description="Whether the account is link-only."
    )
    firstBrokerLoginFlowAlias: str | None = Field(
        default=None, description="The first-broker-login flow alias."
    )
    config: IdentityProviderConfigView | None = Field(
        default=None, description="The allowlisted config view (clientId only)."
    )


class AuthenticatorProvider(BaseModel):
    """The allowlisted non-secret facts of one authenticator provider.

    Upstream describes every provider factory with its id, help text and
    display name; those three facts are the whole allowlist.
    """

    model_config = ConfigDict(extra="ignore")

    id: str | None = Field(default=None, description="The provider id.")
    description: str | None = Field(default=None, description="The provider help text.")
    displayName: str | None = Field(
        default=None, description="The provider display name."
    )
