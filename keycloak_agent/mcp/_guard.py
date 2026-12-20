"""Helpers shared by the typed Keycloak tools."""

from typing import Any

from scion_sdk.config import setting
from scion_sdk.exceptions import RefusalError

from keycloak_agent.api.api_client_realms import _entitled

#: The connector setting naming the application realm (row R006).
REALM_SETTING = "KEYCLOAK_REALM"

#: Refusal codes of the person-lifecycle guard (row R006), riding the SDK
#: typed refusal.
REALM_NOT_ALLOWED = "REALM_NOT_ALLOWED"
WRITE_NOT_APPROVED = "WRITE_NOT_APPROVED"

CONFIRMATION_REQUIRED: dict[str, Any] = {
    "error": "confirmation_required",
    "message": "This call is destructive. Pass confirm=true after the person agrees.",
}


def drop_none(**kwargs: Any) -> dict[str, Any]:
    """Keyword arguments without the unset (None) values."""
    return {k: v for k, v in kwargs.items() if v is not None}


def resolve_realm() -> str:
    """The application realm every person-lifecycle tool acts in.

    Reads the ``KEYCLOAK_REALM`` connector setting and takes no argument that
    could widen it. A call that resolves to the ``master`` realm, or to any
    realm outside the caller's entitled realm catalog, is refused with
    ``REALM_NOT_ALLOWED`` before any request is sent.
    """
    realm = str(setting(REALM_SETTING, "")).strip()
    if not realm or realm == "master":
        raise RefusalError(
            REALM_NOT_ALLOWED,
            "the person-lifecycle tools act in the application realm only; "
            "set KEYCLOAK_REALM to the application realm, never to master",
        )
    try:
        entitled = _entitled("realm", [realm])
    except PermissionError as exc:
        raise RefusalError(
            REALM_NOT_ALLOWED,
            "the realm entitlement catalog is unavailable; the call is refused",
        ) from exc
    if realm not in entitled:
        raise RefusalError(
            REALM_NOT_ALLOWED,
            f"the caller is not entitled to the realm '{realm}'",
        )
    return realm


def require_write_approval(confirmed: bool, action: str) -> None:
    """Refuse an unapproved write before any request is sent (row R006).

    Writes need approval through the SDK confirmation: a call without it
    sends nothing upstream, and arbora previews it first.
    """
    if not confirmed:
        raise RefusalError(
            WRITE_NOT_APPROVED,
            f"{action} needs approval: pass confirm=true after the person "
            "agrees; arbora previews the call first",
        )
