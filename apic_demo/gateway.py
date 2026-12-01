"""Simulated API Connect gateway with two security set-ups.

  * apikey : the common starting point. The DataPower API Gateway checks the
             X-IBM-Client-Id (API key) and the app's plan subscription. The key
             names an *application*, never the person or agent using it.
  * verify : same gateway, with IBM Verify as the third-party OAuth provider.
             Every call still needs the API key, plus a Verify token that is
             introspected, bound to that key, and checked for scope (RBAC) and
             attributes (ABAC). The person (and agent) are forwarded downstream.

A teaching mock of the policy chain, not API Connect configuration.
"""

from __future__ import annotations

from dataclasses import dataclass

from .backends import Integration
from .identity import Verify
from .money import money

# op -> (method + path shown on screen, API product, required OAuth scope)
OPS = {
    "customers.read": ("GET /customers/{id}", "Customer API", "customers:read"),
    "customers.export": ("GET /customers?all=true", "Customer API", "customers:export"),
    "payments.refund": ("POST /refunds", "Payments API", "payments:refund"),
}

# Apps subscribed through the Developer Portal: client_id -> products in its plan.
SUBSCRIPTIONS = {
    "claims-portal-7f3a": {"Customer API", "Payments API"},
    "claims-agent-91bc": {"Customer API"},
}


@dataclass
class Request:
    client_id: str
    op: str
    params: dict
    token: str | None = None


def _check(name: str, ok: bool, detail: str) -> dict:
    return {"check": name, "ok": ok, "detail": detail}


class Gateway:
    def __init__(self, mode: str, integration: Integration, verify: Verify | None = None):
        assert mode in ("apikey", "verify")
        self.mode = mode
        self.integration = integration
        self.verify = verify

    def handle(self, req: Request) -> dict:
        path, product, need = OPS[req.op]
        checks: list[dict] = []

        def deny(status: int) -> dict:
            return {"status": status, "allowed": False, "checks": checks, "path": path,
                    "rows": 0, "amount": 0, "on_behalf_of": None}

        # 1. API key + plan. Present in both modes.
        plan = SUBSCRIPTIONS.get(req.client_id, set())
        if product not in plan:
            checks.append(_check("API key + plan", False,
                                 f"{req.client_id} is not subscribed to {product}."))
            return deny(401)
        checks.append(_check("API key + plan", True,
                             f"Key {req.client_id} is valid and subscribed to {product}."))

        if self.mode == "apikey":
            identity = {"app": req.client_id, "person": None, "agent": None}
            out = self.integration.invoke(req.op, req.params, identity)
            checks.append(_check("Who is calling?", True,
                                 "Unknown. The key identifies the app only, so the backend "
                                 "logs the app and nothing else."))
            return {"status": 200, "allowed": True, "checks": checks, "path": path,
                    "on_behalf_of": None, **out}

        # 2. Verify token, introspected on every call (lifecycle aware).
        info = self.verify.introspect(req.token)
        if not info["active"]:
            checks.append(_check("Verify token introspection", False,
                                 f"active=false: {info['why']}."))
            return deny(401)
        who = info["sub"] + (f" via {info['act']}" if info["act"] else "")
        checks.append(_check("Verify token introspection", True, f"active=true, sub={who}."))

        # 3. Token must belong to the app presenting the key.
        if info["client_id"] != req.client_id:
            checks.append(_check("Key-token binding", False,
                                 f"Token was issued to {info['client_id']}, not {req.client_id}."))
            return deny(401)
        checks.append(_check("Key-token binding", True,
                             "Token was issued to this exact client ID."))

        # 4. RBAC / delegated scope.
        label = "Delegated scope (agent)" if info["act"] else "Scope (RBAC)"
        if need not in info["scope"]:
            have = ", ".join(sorted(info["scope"])) or "none"
            checks.append(_check(label, False, f"Needs {need}; token holds {have}."))
            return deny(403)
        checks.append(_check(label, True, f"{need} granted."))

        # 5. ABAC on the attributes Verify put in the token.
        if req.op == "customers.read":
            region = self.integration.region_of(req.params["id"])
            if region != info["region"]:
                checks.append(_check("Attributes (ABAC)", False,
                                     f"Caller region {info['region']}, record region {region}. "
                                     "Data-residency rule denies."))
                return deny(403)
            checks.append(_check("Attributes (ABAC)", True,
                                 f"Caller and record are both {region}."))
        if req.op == "payments.refund":
            amt, limit = req.params["amount"], info["refund_limit"]
            if amt > limit:
                checks.append(_check("Attributes (ABAC)", False,
                                     f"Refund {money(amt)} exceeds this person's limit of {money(limit)}."))
                return deny(403)
            checks.append(_check("Attributes (ABAC)", True,
                                 f"{money(amt)} is within the {money(limit)} limit."))

        identity = {"app": req.client_id, "person": info["sub"], "agent": info["act"]}
        out = self.integration.invoke(req.op, req.params, identity)
        checks.append(_check("Identity forwarded", True,
                             f"Gateway passes sub={info['sub']}"
                             + (f", act={info['act']}" if info["act"] else "")
                             + " to the integration flow; the backend audit names the person."))
        return {"status": 200, "allowed": True, "checks": checks, "path": path,
                "on_behalf_of": who, **out}
