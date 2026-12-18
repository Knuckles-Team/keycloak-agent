from typing import Any

from scion_sdk.exceptions import RefusalError

from keycloak_agent.api._secrets import redact_representation
from keycloak_agent.api.api_client_base import ApiClientBase


def _exact_email(value: str) -> str:
    """A trimmed email address, or the typed ``INVALID_EMAIL`` refusal."""
    email = str(value or "").strip()
    local, at, domain = email.partition("@")
    if not at or not local or not domain or "." not in domain or "@" in local:
        raise RefusalError(
            "INVALID_EMAIL", "the email argument is not an email address"
        )
    return email

#: Refusal payload of a password reset that omits the confirmation, following
#: the confirm pattern of keycloak_agent/mcp/_guard.py.
PASSWORD_RESET_CONFIRMATION_REQUIRED: dict[str, Any] = {
    "error": "confirmation_required",
    "message": (
        "Password reset is credential-sensitive. "
        "Pass confirm=true after the person agrees."
    ),
}


class Api(ApiClientBase):
    def list_users(self, realm: str, search: str | None = None) -> list:
        """List users in a realm."""
        params = {"search": search} if search else None
        return redact_representation(
            self.request("GET", f"/admin/realms/{realm}/users", params=params)
        )

    def get_user(self, realm: str, user_id: str) -> dict:
        """Get user details."""
        return redact_representation(
            self.request("GET", f"/admin/realms/{realm}/users/{user_id}")
        )

    def create_user(
        self, realm: str, username: str, email: str | None = None, enabled: bool = True
    ) -> dict:
        """Create a user."""
        return self.request(
            "POST",
            f"/admin/realms/{realm}/users",
            data={"username": username, "email": email, "enabled": enabled},
        )

    def delete_user(self, realm: str, user_id: str) -> dict:
        """Delete a user."""
        return self.request("DELETE", f"/admin/realms/{realm}/users/{user_id}")

    def reset_password(
        self,
        realm: str,
        user_id: str,
        password: str,
        temporary: bool = False,
        confirm: bool = False,
    ) -> dict:
        """Reset a user's password.

        Refuses with ``confirmation_required`` unless ``confirm`` is true. The
        password never appears in a tool result, an error or a log: the request
        error path carries the status code only, never the request body.
        """
        if not confirm:
            return dict(PASSWORD_RESET_CONFIRMATION_REQUIRED)
        return self.request(
            "PUT",
            f"/admin/realms/{realm}/users/{user_id}/reset-password",
            data={"type": "password", "value": password, "temporary": temporary},
        )

    def _application_realm(self) -> str:
        """The application realm every person-lifecycle tool acts in (row R006).

        The guard lives in the mcp package and the mcp registrars import this
        module's client through the auth factory, so the import is late.
        """
        from keycloak_agent.mcp._guard import resolve_realm

        return resolve_realm()

    def _require_write_approval(self, confirmed: bool, action: str) -> None:
        """Row R006: an unapproved write sends nothing upstream."""
        from keycloak_agent.mcp._guard import require_write_approval

        require_write_approval(confirmed, action)

    def _exact_user_by_email(self, realm: str, email: str) -> dict | None:
        """The one account whose email equals ``email``, or ``None``.

        GET /admin/realms/{realm}/users with the email as the search query.
        The admin search is a prefix match, so the reply is filtered to
        equality; two accounts sharing the email are refused, never guessed
        between.
        """
        found = self.request(
            "GET", f"/admin/realms/{realm}/users", params={"search": email}
        )
        matches = [
            user
            for user in found or []
            if isinstance(user, dict)
            and str(user.get("email") or "").lower() == email.lower()
        ]
        if len(matches) > 1:
            raise RefusalError(
                "MULTIPLE_USERS_SHARE_EMAIL",
                "more than one account holds this email; no account is returned",
            )
        return matches[0] if matches else None

    def _username_belongs_to_another(
        self, realm: str, username: str, email: str
    ) -> bool:
        """Whether the username is taken by an account with a different email."""
        found = self.request(
            "GET", f"/admin/realms/{realm}/users", params={"search": username}
        )
        return any(
            isinstance(user, dict)
            and user.get("username") == username
            and str(user.get("email") or "").lower() != email.lower()
            for user in found or []
        )

    def find_user_by_email(self, email: str) -> dict:
        """Find one person's account by exact email.

        GET /admin/realms/{realm}/users with the email as the search query.
        The admin search is a prefix match, so the reply is filtered to
        equality: the result is zero or one user and never a list of near
        matches. The found user carries id, username, names, enabled,
        emailVerified, required actions and the names of the groups the user
        is in. A read needs no approval and writes nothing.
        """
        realm = self._application_realm()
        wanted = _exact_email(email)
        user = self._exact_user_by_email(realm, wanted)
        if user is None:
            return {"found": False}
        groups = self.request(
            "GET", f"/admin/realms/{realm}/users/{user.get('id')}/groups"
        )
        return redact_representation(
            {
                "found": True,
                "user": {
                    "id": user.get("id"),
                    "username": user.get("username"),
                    "firstName": user.get("firstName"),
                    "lastName": user.get("lastName"),
                    "enabled": user.get("enabled"),
                    "emailVerified": user.get("emailVerified"),
                    "requiredActions": user.get("requiredActions") or [],
                    "groups": [
                        group.get("name")
                        for group in groups or []
                        if isinstance(group, dict)
                    ],
                },
            }
        )

    def ensure_user(
        self,
        email: str,
        first_name: str | None = None,
        last_name: str | None = None,
        username: str | None = None,
        email_verified: bool = False,
        enabled: bool = True,
        required_actions: list[str] | None = None,
        confirm: bool = False,
    ) -> dict:
        """Ensure a person's account exists, idempotently.

        Looks the user up by exact email (R007): an existing account comes
        back with ``created: false`` and nothing changes; an absent one is
        created and comes back with ``created: true``. A second identical
        call never creates a second user. It sets no password and puts no
        credential in its reply or its audit record; the username defaults
        to the email local part and a taken username with a different email
        is refused.
        """
        realm = self._application_realm()
        self._require_write_approval(confirm, "creating an account")
        wanted = _exact_email(email)
        existing = self._exact_user_by_email(realm, wanted)
        if existing is not None:
            return {"created": False, "user": redact_representation(existing)}
        handle = (username or wanted.partition("@")[0]).strip()
        if self._username_belongs_to_another(realm, handle, wanted):
            raise RefusalError(
                "USERNAME_TAKEN",
                "the username is taken by an account with a different email",
            )
        data: dict[str, Any] = {
            "username": handle,
            "email": wanted,
            "enabled": enabled,
            "emailVerified": email_verified,
        }
        if first_name is not None:
            data["firstName"] = first_name
        if last_name is not None:
            data["lastName"] = last_name
        if required_actions:
            data["requiredActions"] = list(required_actions)
        self.request("POST", f"/admin/realms/{realm}/users", data=data)
        created = self._exact_user_by_email(realm, wanted)
        return {"created": True, "user": redact_representation(created)}
