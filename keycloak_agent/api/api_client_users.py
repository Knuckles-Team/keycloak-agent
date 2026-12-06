from typing import Any

from keycloak_agent.api._secrets import redact_representation
from keycloak_agent.api.api_client_base import ApiClientBase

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
