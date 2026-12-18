from fnmatch import fnmatchcase
from typing import Any
from urllib.parse import quote

from scion_sdk.config import setting
from scion_sdk.exceptions import RefusalError
from scion_sdk.mcp.destructive import destructive_operation

from keycloak_agent.api._secrets import redact_representation
from keycloak_agent.api.api_client_base import ApiClientBase


def _is_email(value: str) -> bool:
    """Whether the value has the shape of an email address."""
    email = str(value or "").strip()
    local, at, domain = email.partition("@")
    return bool(at and local and domain and "." in domain and "@" not in local)


def _privileged_roles() -> set[str]:
    """The administrator role names, read once per call from the setting.

    The ``KEYCLOAK_PRIVILEGED_ROLES`` connector setting is a comma-separated
    list of realm role names whose mapping is refused without the approval
    of the privileged-role confirmation (row R011).
    """
    raw = setting("KEYCLOAK_PRIVILEGED_ROLES", "")
    return {part.strip().lower() for part in str(raw or "").split(",") if part.strip()}


#: The default allowed action set and lifespan cap of the actions email
#: (row R012); twelve hours, the identity provider's own default.
DEFAULT_EMAIL_ACTIONS = "UPDATE_PASSWORD,VERIFY_EMAIL,UPDATE_PROFILE"
DEFAULT_EMAIL_LIFESPAN = 43200


def _allowed_email_actions() -> set[str]:
    """The action names the realm may email links for (row R012).

    The ``KEYCLOAK_EMAIL_ACTIONS_ALLOWED`` connector setting is a
    comma-separated list of required-action names; a name outside it is
    refused with ``ACTION_NOT_ALLOWED``.
    """
    raw = setting("KEYCLOAK_EMAIL_ACTIONS_ALLOWED", DEFAULT_EMAIL_ACTIONS)
    return {part.strip().upper() for part in str(raw or "").split(",") if part.strip()}


def _email_lifespan_cap() -> int:
    """The seconds an emailed link may live for at most (row R012).

    The ``KEYCLOAK_EMAIL_ACTIONS_LIFESPAN`` connector setting caps the
    lifespan of the generated token; a longer requested lifespan is
    capped, never granted.
    """
    raw = setting("KEYCLOAK_EMAIL_ACTIONS_LIFESPAN", str(DEFAULT_EMAIL_LIFESPAN))
    try:
        cap = int(str(raw).strip())
    except ValueError:
        cap = DEFAULT_EMAIL_LIFESPAN
    return cap if cap > 0 else DEFAULT_EMAIL_LIFESPAN


def _exact_email(value: str) -> str:
    """A trimmed email address, or the typed ``INVALID_EMAIL`` refusal."""
    email = str(value or "").strip()
    if not _is_email(email):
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

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
    def create_user(
        self, realm: str, username: str, email: str | None = None, enabled: bool = True
    ) -> dict:
        """Create a user.

        A person-lifecycle write: the served tool carries the destructive
        effect, the owner-approval gate until ``approval_required`` lands.
        """
        return self.request(
            "POST",
            f"/admin/realms/{realm}/users",
            data={"username": username, "email": email, "enabled": enabled},
        )

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
    def delete_user(self, realm: str, user_id: str) -> dict:
        """Delete a user.

        The separate destructive tool row R009 leaves deletion to: the
        served tool carries the destructive effect, the owner-approval gate
        until ``approval_required`` lands.
        """
        return self.request("DELETE", f"/admin/realms/{realm}/users/{user_id}")

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2
    # A credential change: the destructive effect is the owner-approval gate
    # until the SDK's approval_required lands, and arbora previews it first.
    @destructive_operation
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
        error path carries the status code only, never the request body. The
        ``confirm`` argument is the second layer; the approval comes from
        arbora's plan and the owner, never from this flag.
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

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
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
        is refused. The ``confirm`` argument is the second layer; the
        approval comes from arbora's plan and the owner, never from this
        flag.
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

    def _get_user_or_refuse(self, realm: str, user_id: str) -> dict:
        """The user representation, or the typed ``USER_NOT_FOUND`` refusal."""
        try:
            user = self.request("GET", f"/admin/realms/{realm}/users/{user_id}")
        except Exception as exc:
            if "API error: 404" in str(exc):
                raise RefusalError(
                    "USER_NOT_FOUND", "the named user does not exist"
                ) from exc
            raise
        if not isinstance(user, dict):
            raise RefusalError("USER_NOT_FOUND", "the named user does not exist")
        return user

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
    def update_user(
        self,
        user_id: str,
        first_name: str | None = None,
        last_name: str | None = None,
        email: str | None = None,
        attributes: dict[str, Any] | None = None,
        required_actions: list[str] | None = None,
        confirm: bool = False,
    ) -> dict:
        """Change the details of one user and keep what was not given.

        Reads the representation, merges — never replaces — the attributes
        it was not given, writes the merged representation and re-reads the
        user. Setting the state the user already holds reports
        ``changed: false``. Deletion stays a separate destructive tool,
        ``keycloak_delete_user``. The ``confirm`` argument is the second
        layer; the approval comes from arbora's plan and the owner, never
        from this flag.
        """
        realm = self._application_realm()
        self._require_write_approval(confirm, "updating an account")
        if email is not None and not _is_email(email):
            raise RefusalError(
                "INVALID_ARGUMENT", "the email argument is not an email address"
            )
        current = self._get_user_or_refuse(realm, user_id)
        merged = dict(current)
        changed = False
        for key, value in (
            ("firstName", first_name),
            ("lastName", last_name),
            ("email", email),
        ):
            if value is not None:
                merged[key] = value
                changed |= current.get(key) != value
        if required_actions is not None:
            merged["requiredActions"] = list(required_actions)
            changed |= (current.get("requiredActions") or []) != list(required_actions)
        if attributes:
            held = current.get("attributes") or {}
            merged["attributes"] = {**held, **attributes}
            changed |= merged["attributes"] != held
        if not changed:
            return {"changed": False, "user": redact_representation(current)}
        self.request("PUT", f"/admin/realms/{realm}/users/{user_id}", data=merged)
        user = self.request("GET", f"/admin/realms/{realm}/users/{user_id}")
        return {"changed": True, "user": redact_representation(user)}

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
    def set_user_enabled(
        self, user_id: str, enabled: bool, confirm: bool = False
    ) -> dict:
        """Set whether one user's account is enabled.

        Disabling is the offboarding step that keeps the account and its
        history, and it is reversible. Setting the state the account already
        holds succeeds with ``changed: false`` and sends no write. The
        ``confirm`` argument is the second layer; the approval comes from
        arbora's plan and the owner, never from this flag.
        """
        realm = self._application_realm()
        self._require_write_approval(confirm, "changing the enabled state")
        current = self._get_user_or_refuse(realm, user_id)
        if current.get("enabled") == enabled:
            return {"changed": False, "user": redact_representation(current)}
        merged = dict(current)
        merged["enabled"] = enabled
        self.request("PUT", f"/admin/realms/{realm}/users/{user_id}", data=merged)
        user = self.request("GET", f"/admin/realms/{realm}/users/{user_id}")
        return {"changed": True, "user": redact_representation(user)}

    def resolve_group(self, group: str) -> dict:
        """Resolve a group name or full path to the group's id.

        GET /admin/realms/{realm}/groups with the name as the search, or
        GET /admin/realms/{realm}/group-by-path/{path} when the argument is
        a full path. Several groups carrying the name are refused, never
        guessed between; an unknown group is refused and is never created.
        A read needs no approval and writes nothing.
        """
        realm = self._application_realm()
        name = str(group or "").strip()
        if not name:
            raise RefusalError("GROUP_NOT_FOUND", "the group argument is empty")
        if name.startswith("/"):
            path = quote(name, safe="")
            try:
                found = self.request(
                    "GET", f"/admin/realms/{realm}/group-by-path/{path}"
                )
            except Exception as exc:
                if "API error: 404" in str(exc):
                    raise RefusalError(
                        "GROUP_NOT_FOUND", "the named group does not exist"
                    ) from exc
                raise
            if not isinstance(found, dict) or not found.get("id"):
                raise RefusalError("GROUP_NOT_FOUND", "the named group does not exist")
            return {
                "group": {
                    "id": found.get("id"),
                    "name": found.get("name"),
                    "path": found.get("path"),
                }
            }
        found = self.request(
            "GET", f"/admin/realms/{realm}/groups", params={"search": name}
        )
        matches = [
            entry
            for entry in found or []
            if isinstance(entry, dict)
            and str(entry.get("name") or "").lower() == name.lower()
        ]
        if len(matches) > 1:
            raise RefusalError(
                "GROUP_AMBIGUOUS",
                "several groups carry this name; the full path names one",
            )
        if not matches:
            raise RefusalError("GROUP_NOT_FOUND", "the named group does not exist")
        entry = matches[0]
        return {
            "group": {
                "id": entry.get("id"),
                "name": entry.get("name"),
                "path": entry.get("path"),
            }
        }

    def _group_of_user(self, realm: str, user_id: str) -> list:
        """The groups the user is in, by id."""
        held = self.request("GET", f"/admin/realms/{realm}/users/{user_id}/groups")
        return [
            entry.get("id")
            for entry in held or []
            if isinstance(entry, dict) and entry.get("id")
        ]

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
    def add_user_to_group(
        self, user_id: str, group: str, confirm: bool = False
    ) -> dict:
        """Add a user to a group, idempotently.

        PUT /admin/realms/{realm}/users/{user-id}/groups/{groupId} after
        the group is resolved to its id. Adding a member that is already
        in the group returns ``changed: false`` and sends no write; the
        group is resolved, never created. The ``confirm`` argument is the
        second layer; the approval comes from arbora's plan and the owner,
        never from this flag.
        """
        realm = self._application_realm()
        self._require_write_approval(confirm, "adding a user to a group")
        self._get_user_or_refuse(realm, user_id)
        resolved = self.resolve_group(group)
        group_id = resolved["group"]["id"]
        if group_id in self._group_of_user(realm, user_id):
            return {"changed": False, "user": user_id, "group": resolved["group"]}
        self.request("PUT", f"/admin/realms/{realm}/users/{user_id}/groups/{group_id}")
        return {"changed": True, "user": user_id, "group": resolved["group"]}

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
    def remove_user_from_group(
        self, user_id: str, group: str, confirm: bool = False
    ) -> dict:
        """Remove a user from a group, idempotently.

        DELETE /admin/realms/{realm}/users/{user-id}/groups/{groupId} after
        the group is resolved to its id. Removing a member that is not in
        the group returns ``changed: false`` and sends no write; the group
        is resolved, never created. The ``confirm`` argument is the second
        layer; the approval comes from arbora's plan and the owner, never
        from this flag.
        """
        realm = self._application_realm()
        self._require_write_approval(confirm, "removing a user from a group")
        self._get_user_or_refuse(realm, user_id)
        resolved = self.resolve_group(group)
        group_id = resolved["group"]["id"]
        if group_id not in self._group_of_user(realm, user_id):
            return {"changed": False, "user": user_id, "group": resolved["group"]}
        self.request(
            "DELETE", f"/admin/realms/{realm}/users/{user_id}/groups/{group_id}"
        )
        return {"changed": True, "user": user_id, "group": resolved["group"]}

    def list_group_members(self, group: str) -> dict:
        """Read the members of a group by name or full path.

        GET /admin/realms/{realm}/groups/{group-id}/members after the
        group is resolved to its id. A read needs no approval and writes
        nothing; an unknown group is refused, never created.
        """
        realm = self._application_realm()
        resolved = self.resolve_group(group)
        members = self.request(
            "GET",
            f"/admin/realms/{realm}/groups/{resolved['group']['id']}/members",
        )
        return {
            "group": resolved["group"],
            "members": [
                redact_representation(member)
                for member in members or []
                if isinstance(member, dict)
            ],
        }

    def _role_or_refuse(self, realm: str, name: str) -> dict:
        """The role representation by name, or the typed ``ROLE_NOT_FOUND``."""
        try:
            role = self.request(
                "GET", f"/admin/realms/{realm}/roles/{quote(name, safe='')}"
            )
        except Exception as exc:
            if "API error: 404" in str(exc):
                raise RefusalError(
                    "ROLE_NOT_FOUND", "the named realm role does not exist"
                ) from exc
            raise
        if not isinstance(role, dict) or not role.get("id"):
            raise RefusalError("ROLE_NOT_FOUND", "the named realm role does not exist")
        return role

    def _direct_realm_roles(self, realm: str, user_id: str) -> list:
        """The realm roles mapped directly to the user."""
        held = self.request(
            "GET", f"/admin/realms/{realm}/users/{user_id}/role-mappings/realm"
        )
        return [role for role in held or [] if isinstance(role, dict)]

    def list_user_realm_roles(self, user_id: str) -> dict:
        """Read the realm roles mapped to a user, direct and effective apart.

        GET /admin/realms/{realm}/users/{user-id}/role-mappings/realm for
        the direct mappings and the same path under /composite for the
        effective ones, so a role a group grants is marked apart from one
        the user holds directly. A read needs no approval and writes
        nothing.
        """
        realm = self._application_realm()
        self._get_user_or_refuse(realm, user_id)
        direct = self._direct_realm_roles(realm, user_id)
        effective = self.request(
            "GET",
            f"/admin/realms/{realm}/users/{user_id}/role-mappings/realm/composite",
        )
        return {
            "user": user_id,
            "direct": [role.get("name") for role in direct],
            "effective": [
                role.get("name") for role in effective or [] if isinstance(role, dict)
            ],
        }

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
    def add_realm_roles_to_user(
        self,
        user_id: str,
        roles: list[str],
        confirm: bool = False,
        privileged_confirm: bool = False,
    ) -> dict:
        """Map realm roles to a user, idempotently.

        POST /admin/realms/{realm}/users/{user-id}/role-mappings/realm for
        the roles the user does not already hold directly; mapping a role
        the user already holds returns ``changed: false`` and sends no
        write. A role whose name is in the ``KEYCLOAK_PRIVILEGED_ROLES``
        setting is refused with ``PRIVILEGED_ROLE_NOT_APPROVED`` unless
        the call also carries ``privileged_confirm``, so a routine
        onboarding can never grant an administrator role. The ``confirm``
        and ``privileged_confirm`` arguments are the second layer; the
        approval comes from arbora's plan and the owner, never from these
        flags.
        """
        realm = self._application_realm()
        self._require_write_approval(confirm, "mapping realm roles to a user")
        privileged = _privileged_roles()
        self._get_user_or_refuse(realm, user_id)
        wanted = [str(name).strip() for name in roles or [] if str(name or "").strip()]
        if not wanted:
            return {"changed": False, "user": user_id, "roles": []}
        resolved = [self._role_or_refuse(realm, name) for name in wanted]
        flagged = [
            str(role.get("name"))
            for role in resolved
            if str(role.get("name") or "").lower() in privileged
        ]
        if flagged and not privileged_confirm:
            raise RefusalError(
                "PRIVILEGED_ROLE_NOT_APPROVED",
                "the call would map an administrator role; pass "
                "privileged_confirm=true after the person agrees",
            )
        held = {
            str(role.get("name") or "").lower()
            for role in self._direct_realm_roles(realm, user_id)
        }
        missing = [
            role for role in resolved if str(role.get("name") or "").lower() not in held
        ]
        if not missing:
            return {
                "changed": False,
                "user": user_id,
                "roles": [str(role.get("name")) for role in resolved],
            }
        self.request(
            "POST",
            f"/admin/realms/{realm}/users/{user_id}/role-mappings/realm",
            data=[{"id": role.get("id"), "name": role.get("name")} for role in missing],
        )
        return {
            "changed": True,
            "user": user_id,
            "roles": [str(role.get("name")) for role in resolved],
        }

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
    def remove_realm_roles_from_user(
        self, user_id: str, roles: list[str], confirm: bool = False
    ) -> dict:
        """Unmap realm roles from a user, idempotently.

        DELETE /admin/realms/{realm}/users/{user-id}/role-mappings/realm
        for the roles the user actually holds directly; removing a role
        the user does not hold returns ``changed: false`` and sends no
        write. Withdrawal never needs the privileged-role confirmation. The
        ``confirm`` argument is the second layer; the approval comes from
        arbora's plan and the owner, never from this flag.
        """
        realm = self._application_realm()
        self._require_write_approval(confirm, "unmapping realm roles from a user")
        self._get_user_or_refuse(realm, user_id)
        wanted = [str(name).strip() for name in roles or [] if str(name or "").strip()]
        if not wanted:
            return {"changed": False, "user": user_id, "roles": []}
        resolved = [self._role_or_refuse(realm, name) for name in wanted]
        held = {
            str(role.get("name") or "").lower()
            for role in self._direct_realm_roles(realm, user_id)
        }
        removable = [
            role for role in resolved if str(role.get("name") or "").lower() in held
        ]
        if not removable:
            return {
                "changed": False,
                "user": user_id,
                "roles": [str(role.get("name")) for role in resolved],
            }
        self.request(
            "DELETE",
            f"/admin/realms/{realm}/users/{user_id}/role-mappings/realm",
            data=[
                {"id": role.get("id"), "name": role.get("name")} for role in removable
            ],
        )
        return {
            "changed": True,
            "user": user_id,
            "roles": [str(role.get("name")) for role in resolved],
        }

    def _require_registered_redirect(
        self, realm: str, client_id: str, redirect_uri: str
    ) -> None:
        """Refuse a redirect that is not a registered redirect of the client."""
        clients = self.request(
            "GET", f"/admin/realms/{realm}/clients", params={"clientId": client_id}
        )
        registered: list[str] = []
        for client in clients or []:
            if isinstance(client, dict) and client.get("clientId") == client_id:
                registered = [
                    str(uri) for uri in client.get("redirectUris") or [] if uri
                ]
                break
        if not registered:
            raise RefusalError(
                "REDIRECT_NOT_REGISTERED",
                "the client holds no registered redirects",
            )
        if not any(fnmatchcase(redirect_uri, pattern) for pattern in registered):
            raise RefusalError(
                "REDIRECT_NOT_REGISTERED",
                "the redirect is not a registered redirect of the client",
            )

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012
    # The destructive effect is the owner-approval gate until the SDK's
    # approval_required lands: arbora's plan and the owner approve through it.
    @destructive_operation
    def send_actions_email(
        self,
        user_id: str,
        actions: list[str],
        lifespan: int | None = None,
        client_id: str | None = None,
        redirect_uri: str | None = None,
        confirm: bool = False,
    ) -> dict:
        """Send the user a first-login or password-reset link.

        PUT /admin/realms/{realm}/users/{user-id}/execute-actions-email:
        the identity provider creates and sends the link for the named
        required actions; the reply holds ``sent: true``, the actions and
        the expiry only, and no link, token or password reaches the
        caller. The allowed action set and the lifespan cap are connector
        settings; a realm without a mail transport is refused and sends
        nothing, so the caller can fall back to another path. The
        ``confirm`` argument is the second layer; the approval comes from
        arbora's plan and the owner, never from this flag.
        """
        realm = self._application_realm()
        self._require_write_approval(confirm, "sending an actions email")
        allowed = _allowed_email_actions()
        named = [str(action).strip().upper() for action in actions or []]
        if not named or any(action not in allowed for action in named):
            raise RefusalError(
                "ACTION_NOT_ALLOWED",
                "the call names an action outside the allowed set",
            )
        cap = _email_lifespan_cap()
        expiry = cap if lifespan is None else max(1, min(int(lifespan), cap))
        current = self._get_user_or_refuse(realm, user_id)
        if not str(current.get("email") or "").strip():
            raise RefusalError(
                "USER_HAS_NO_EMAIL", "the account holds no email address"
            )
        params: dict[str, Any] = {"lifespan": expiry}
        if client_id is not None:
            params["client_id"] = str(client_id)
        if redirect_uri is not None:
            if client_id is None:
                raise RefusalError(
                    "REDIRECT_NOT_REGISTERED",
                    "the redirect names no client to be a redirect of",
                )
            self._require_registered_redirect(realm, str(client_id), str(redirect_uri))
            params["redirect_uri"] = str(redirect_uri)
        try:
            self.request(
                "PUT",
                f"/admin/realms/{realm}/users/{user_id}/execute-actions-email",
                params=params,
                data=named,
            )
        except Exception as exc:
            if "API error: 400" in str(exc):
                raise RefusalError(
                    "MAIL_TRANSPORT_UNCONFIGURED",
                    "the realm has no mail transport configured; no email was sent",
                ) from exc
            if "API error: 404" in str(exc):
                raise RefusalError(
                    "USER_NOT_FOUND", "the named user does not exist"
                ) from exc
            raise
        return {"sent": True, "actions": named, "expiry": expiry}

    def list_federated_identities(self, user_id: str) -> dict:
        """Read the external identity links of a user.

        GET /admin/realms/{realm}/users/{user-id}/federated-identity:
        every link carries the provider alias and the external user name,
        never a token, and the reply passes redact_representation. A read
        needs no approval and writes nothing.
        """
        realm = self._application_realm()
        self._get_user_or_refuse(realm, user_id)
        links = self.request(
            "GET", f"/admin/realms/{realm}/users/{user_id}/federated-identity"
        )
        return redact_representation(
            {
                "user": user_id,
                "identities": [
                    {
                        "provider": link.get("identityProvider"),
                        "userName": link.get("userName"),
                    }
                    for link in links or []
                    if isinstance(link, dict)
                ],
            }
        )

    # spec: CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013
    # A state-changing write: the destructive effect is the owner-approval
    # gate until the SDK's approval_required lands.
    @destructive_operation
    def logout_user(self, user_id: str, confirm: bool = False) -> dict:
        """End every session of a user, the offboarding step.

        POST /admin/realms/{realm}/users/{user-id}/logout ends every
        session, so a disabled account stops working at once; the realm
        counts the sessions first, and with no session the call returns
        ``ended: 0`` and sends no logout. The logout needs approval;
        counting the sessions is a read. The ``confirm`` argument is the
        second layer; the approval comes from arbora's plan and the owner,
        never from this flag.
        """
        realm = self._application_realm()
        self._require_write_approval(confirm, "ending the user's sessions")
        self._get_user_or_refuse(realm, user_id)
        sessions = self.request(
            "GET", f"/admin/realms/{realm}/users/{user_id}/sessions"
        )
        count = len([s for s in sessions or [] if isinstance(s, dict)])
        if count == 0:
            return {"ended": 0, "user": user_id}
        self.request("POST", f"/admin/realms/{realm}/users/{user_id}/logout")
        return {"ended": count, "user": user_id}
