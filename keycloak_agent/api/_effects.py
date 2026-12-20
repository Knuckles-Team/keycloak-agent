"""The one declared mechanism for the connector's write effects (row R002.4).

Every client method that declares its OWN write HTTP verb (POST, PUT, PATCH,
DELETE) carries the SDK's ``@destructive_operation`` declaration, so the
served tool is gated with a per-call confirmation. The mechanism keys only
on the verb each method declares for itself — the ``__http_method__``
attribute, else the verb the SDK infers from the method's own request — and
never on the method name or the tool name. A method that already carries the
declaration (the person-lifecycle rows of connector-identity) is left
untouched, so the mechanism is idempotent.
"""

from __future__ import annotations

import importlib
import inspect
import pkgutil

from scion_sdk.mcp.destructive import destructive_operation, is_declared_destructive
from scion_sdk.mcp.method_tools import operation_verb

__all__ = ["WRITE_VERBS", "declare_write_effects"]

#: The HTTP verbs that change state upstream. A method declaring one of them
#: is a write, whatever its name says.
WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def _is_base_infra(cls: type) -> bool:
    """Whether the class holds auth/pagination machinery, never an operation.

    The fleet's base-infra convention (the SDK's own): a ``Base`` suffix or
    prefix, a leading underscore ignored before matching. ``ApiClientBase``
    is such a class: its methods are never served as tools.
    """
    core = cls.__name__.lstrip("_")
    return core.endswith("Base") or core.startswith("Base")


def _api_modules():
    """Every submodule of :mod:`keycloak_agent.api`, in package order."""
    api_pkg = importlib.import_module("keycloak_agent.api")
    for module in pkgutil.iter_modules(api_pkg.__path__):
        yield importlib.import_module(f"keycloak_agent.api.{module.name}")


def declare_write_effects() -> None:
    """Declare every Api method whose own verb is a write verb destructive."""
    for mod in _api_modules():
        for _, cls in inspect.getmembers(mod, inspect.isclass):
            if cls.__module__ != mod.__name__ or _is_base_infra(cls):
                continue
            for name, fn in vars(cls).items():
                if name.startswith("_") or not callable(fn):
                    continue
                verb = getattr(fn, "__http_method__", None) or operation_verb(fn)
                if verb in WRITE_VERBS and not is_declared_destructive(fn):
                    destructive_operation(fn)
