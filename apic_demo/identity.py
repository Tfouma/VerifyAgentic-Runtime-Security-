"""Simulated identity layer: Active Directory plus an IBM Verify-style IdP.

A teaching mock, not IBM code. It models the behaviour the demo needs to show:

  * AD is the source of truth for people (role, region, enabled/disabled).
  * Verify reads AD (in a real tenant: Verify Bridge / identity agent sync),
    issues OAuth tokens whose scopes come from the person's role (RBAC) and
    whose claims carry attributes (ABAC), applies adaptive access at sign-in,
    exchanges a person's token for a narrower agent token (RFC 8693 style),
    binds every client ID (the API key) to an accountable owner, and answers
    token introspection (RFC 7662 style) for the gateway.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# RBAC: which API scopes each AD role may be granted.
ROLE_SCOPES: dict[str, set[str]] = {
    "csr": {"customers:read", "payments:refund"},
    "team-lead": {"customers:read", "customers:export", "payments:refund"},
    "analyst": {"customers:read", "customers:export"},
}

# ABAC input: the refund authority attached to each role (see money.CURRENCY).
ROLE_REFUND_LIMIT: dict[str, int] = {"csr": 1_000, "team-lead": 10_000, "analyst": 0}


@dataclass
class ADAccount:
    uid: str
    name: str
    role: str
    region: str  # CA | US
    enabled: bool = True


@dataclass
class ActiveDirectory:
    accounts: dict[str, ADAccount] = field(default_factory=dict)

    def add(self, acct: ADAccount) -> None:
        self.accounts[acct.uid] = acct

    def disable(self, uid: str) -> None:
        self.accounts[uid].enabled = False


@dataclass
class Client:
    """An application or agent registered in Verify. client_id == the API key."""

    client_id: str
    name: str
    owner: str        # accountable person (the "id <-> API key" binding)
    kind: str         # app | agent
    scope_ceiling: set[str]


@dataclass
class Token:
    jti: str
    sub: str
    client_id: str
    scope: set[str]
    claims: dict
    act: str | None = None  # agent acting on behalf of `sub`
    revoked: bool = False


@dataclass
class SignIn:
    token: Token | None
    ok: bool
    check: str
    detail: str


class Verify:
    def __init__(self, ad: ActiveDirectory):
        self.ad = ad
        self.clients: dict[str, Client] = {}
        self.tokens: dict[str, Token] = {}
        self._n = 0

    # -- registration (portal onboarding writes here) -------------------------
    def register_client(self, client: Client) -> None:
        self.clients[client.client_id] = client

    def _mint(self, **kw) -> Token:
        self._n += 1
        tok = Token(jti=f"vf-tok-{self._n:04d}", **kw)
        self.tokens[tok.jti] = tok
        return tok

    # -- sign-in with adaptive access ----------------------------------------
    def sign_in(self, uid: str, client_id: str, scope: set[str], *,
                context: str = "usual", mfa_passed: bool = True) -> SignIn:
        acct = self.ad.accounts.get(uid)
        if acct is None or not acct.enabled:
            return SignIn(None, False, "Verify sign-in",
                          f"{uid} is disabled in AD; Verify refuses to issue a token.")
        if context != "usual" and not mfa_passed:
            return SignIn(None, False, "Verify adaptive access",
                          "New device and country at 03:10. Risk is high, so Verify "
                          "demands MFA. The attacker has the password, not the phone. No token.")
        granted = scope & ROLE_SCOPES[acct.role] & self.clients[client_id].scope_ceiling
        tok = self._mint(
            sub=uid, client_id=client_id, scope=granted,
            claims={"role": acct.role, "region": acct.region,
                    "refund_limit": ROLE_REFUND_LIMIT[acct.role],
                    "acr": "mfa" if context != "usual" else "pwd+device"},
        )
        how = "with step-up MFA" if context != "usual" else "low risk, known device"
        return SignIn(tok, True, "Verify sign-in",
                      f"{acct.name} signed in ({how}). Scopes from role '{acct.role}': "
                      f"{', '.join(sorted(granted))}.")

    # -- delegation to an AI agent --------------------------------------------
    def exchange(self, subject: Token, agent_client_id: str, scope: set[str],
                 max_records: int) -> Token:
        agent = self.clients[agent_client_id]
        return self._mint(
            sub=subject.sub, client_id=agent_client_id,
            scope=scope & subject.scope & agent.scope_ceiling,
            claims={**subject.claims, "max_records": max_records},
            act=agent_client_id,
        )

    # -- what the gateway calls on every request -----------------------------
    def introspect(self, jti: str | None) -> dict:
        tok = self.tokens.get(jti or "")
        if tok is None:
            return {"active": False, "why": "no token presented"}
        if tok.revoked:
            return {"active": False, "why": "token revoked"}
        acct = self.ad.accounts.get(tok.sub)
        if acct is None or not acct.enabled:
            return {"active": False,
                    "why": f"{tok.sub} was disabled in AD; Verify lifecycle "
                           "sync marks every session for that person inactive"}
        return {"active": True, "sub": tok.sub, "client_id": tok.client_id,
                "scope": set(tok.scope), "act": tok.act, **tok.claims}
