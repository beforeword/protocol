"""Kirill Shebetov · beforeword.xyz · application scope before either model call."""
from hashlib import sha256

from .operation import OperationHost, POLICY
from integrations.decision.python.decision import _literal


class _ScopedRoute(OperationHost):
    __slots__ = ()

    def _session(self, ticket):
        # Keep the original ticket checks, request ID and one-use history.
        # Distinct ledger scopes prevent an ordinary operation ticket from
        # entering this route, even when two workers open the same database.
        original = super()._session(ticket)
        return original._ledger.session(
            ticket[3:35].hex(), "application-EXTRACT-v1:" + sha256(ticket).hexdigest()
        )


class ScopedOperationHost:
    """Reserve once, then require an explicit application EXTRACT instruction."""

    __slots__ = ("__route",)

    def __init__(self, path, *, create=False):
        self.__route = _ScopedRoute(path, create=create)

    def issue(self, data=None, *args, **kwargs):
        """issue(data, policy, operation) -> private ticket or None.

        The application supplies the policy and operation directly. Any wrong,
        missing, duplicate or extra authorization consumes a valid new triple.
        """
        ticket = self.__route.issue(data, POLICY)
        if ticket is None:
            return None
        # Parse after reservation so duplicate or extra authorization arguments
        # also fail closed. Never dispatch equality on user-supplied values.
        if len(args) <= 2 and all(type(k) is str for k in kwargs):
            policy = args[0] if args else kwargs.pop("policy", None)
            operation = args[1] if len(args) == 2 else kwargs.pop("operation", None)
            if not kwargs and _literal(policy, POLICY) and _literal(operation, "EXTRACT"):
                return ticket
        self.__route.cancel(ticket)
        return None

    def take(self, ticket=None, proposal=None, *extra, **kwargs):
        return self.__route.take(ticket, proposal, *extra, **kwargs)

    def cancel(self, ticket=None, *extra, **kwargs):
        return self.__route.cancel(ticket, *extra, **kwargs)
