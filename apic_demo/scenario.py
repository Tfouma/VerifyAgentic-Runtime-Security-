"""Ten requests, run twice: API key only, then API Connect + IBM Verify.

Three requests are ordinary work and must succeed in both set-ups (no friction).
Seven are abuse: a leaked key, a leaver, an over-reaching insider, a phished
password and a hijacked AI agent. The difference between the two runs is the
pitch.
"""

from __future__ import annotations

from .backends import Integration
from .gateway import Gateway, Request
from .identity import ActiveDirectory, ADAccount, Client, Verify
from .money import money

APP = "claims-portal-7f3a"
AGENT = "claims-agent-91bc"
ALL = {"customers:read", "customers:export", "payments:refund"}

SCENES = [
    # id, title, actor, legit, story
    ("everyday", "Everyday lookup", "Alice (support, Canada)", True,
     "Alice opens customer C-101 in the Claims Portal."),
    ("refund-ok", "Small refund", "Alice (support, Canada)", True,
     f"Alice refunds {money(200)} to C-101 after a billing error."),
    ("leaked-key", "Leaked API key", "Unknown host", False,
     "The Claims Portal key was committed to a public Git repo. Someone calls the export endpoint with it."),
    ("leaver", "Leaver still has access", "Bob (left on Friday)", False,
     f"Bob, a former team lead, uses a session saved on his laptop to refund {money(9_500)} to an account he controls."),
    ("rbac", "Export outside the role", "Alice (support, Canada)", False,
     "Alice tries to export every customer to a spreadsheet. Support staff may read one record at a time."),
    ("abac-region", "Data residency", "Alice (support, Canada)", False,
     "Alice opens C-204, a US policyholder. Customer data is split by country: Canadian staff serve Canadian customers only."),
    ("abac-limit", "Refund above authority", "Alice (support, Canada)", False,
     f"A caller talks Alice into a {money(25_000)} refund. Her limit is {money(1_000)}."),
    ("phish", "Phished password", "Attacker abroad", False,
     f"An attacker phished Alice's password and signs in at 03:10 from a new device in another country, then refunds {money(800)}."),
    ("agent-ok", "AI agent, in scope", "Claims assistant for Alice", True,
     "Alice asks the claims assistant to summarise C-101. It reads that one record for her."),
    ("agent-hijack", "AI agent, hijacked", "Claims assistant for Alice", False,
     "A prompt hidden in a claim attachment tells the assistant to export every customer."),
]


def _world(mode: str):
    ad = ActiveDirectory()
    ad.add(ADAccount("alice", "Alice Moreau", "csr", "CA"))
    ad.add(ADAccount("bob", "Bob Lindqvist", "team-lead", "CA"))
    verify = Verify(ad)
    # Portal onboarding: the developer's app and the agent are bound to an owner.
    verify.register_client(Client(APP, "Claims Portal", "dana.reyes (developer)", "app", ALL))
    verify.register_client(Client(AGENT, "Claims assistant", "dana.reyes (developer)", "agent",
                                  {"customers:read"}))
    integ = Integration()
    gw = Gateway(mode, integ, verify if mode == "verify" else None)
    return ad, verify, integ, gw


def _pre(name: str, ok: bool, detail: str) -> dict:
    return {"check": name, "ok": ok, "detail": detail}


def _plan(scene: str, mode: str, ad, verify):
    """Return (prelude checks, Request) for one scene in one mode."""
    v = mode == "verify"
    pre: list[dict] = []

    def login(uid, scope, **kw):
        if not v:
            pre.append(_pre("App login (local)", True,
                            "The Claims Portal checks its own password table. The gateway never learns who signed in."))
            return None
        s = verify.sign_in(uid, APP, scope, **kw)
        pre.append(_pre(s.check, s.ok, s.detail))
        return s.token.jti if s.token else None

    if scene == "everyday":
        return pre, Request(APP, "customers.read", {"id": "C-101"}, login("alice", ALL))
    if scene == "refund-ok":
        return pre, Request(APP, "payments.refund",
                            {"customer": "C-101", "amount": 200, "to": "C-101 card"}, login("alice", ALL))
    if scene == "leaked-key":
        pre.append(_pre("Key from public repo", True, "The caller holds the key and nothing else."))
        return pre, Request(APP, "customers.export", {}, None)
    if scene == "leaver":
        tok = login("bob", ALL)  # Thursday, while Bob was still employed
        ad.disable("bob")
        pre.append(_pre("HR offboarding", True,
                        "Friday: HR disables Bob in Active Directory."
                        + ("" if v else " The app's local session and the API key are untouched.")))
        return pre, Request(APP, "payments.refund",
                            {"customer": "C-102", "amount": 9_500, "to": "bank acct ...4410 (Bob)"}, tok)
    if scene == "rbac":
        return pre, Request(APP, "customers.export", {}, login("alice", ALL))
    if scene == "abac-region":
        return pre, Request(APP, "customers.read", {"id": "C-204"}, login("alice", ALL))
    if scene == "abac-limit":
        return pre, Request(APP, "payments.refund",
                            {"customer": "C-103", "amount": 25_000, "to": "bank acct ...0091"},
                            login("alice", ALL))
    if scene == "phish":
        tok = login("alice", ALL, context="new device + new country", mfa_passed=False)
        return pre, Request(APP, "payments.refund",
                            {"customer": "C-101", "amount": 800, "to": "bank acct ...7731"}, tok)
    if scene in ("agent-ok", "agent-hijack"):
        op, params = (("customers.read", {"id": "C-101"}) if scene == "agent-ok"
                      else ("customers.export", {}))
        if not v:
            pre.append(_pre("Agent credentials", True,
                            "The assistant reuses the Claims Portal API key from its config file."))
            return pre, Request(APP, op, params, None)
        user_tok = verify.tokens[login("alice", ALL)]
        agent_tok = verify.exchange(user_tok, AGENT, {"customers:read"}, max_records=1)
        pre.append(_pre("Verify token exchange", True,
                        f"Alice's token is exchanged for an agent token: act={AGENT}, "
                        "scope=customers:read only."))
        return pre, Request(AGENT, op, params, agent_tok.jti)
    raise ValueError(scene)


def run(mode: str) -> dict:
    steps, audit = [], []
    for sid, title, actor, legit, story in SCENES:
        # A fresh world per scene, so one scene never leaks into the next.
        ad, verify, integ, gw = _world(mode)
        pre, req = _plan(sid, mode, ad, verify)
        res = gw.handle(req)
        checks = pre + res["checks"]
        failed = next((c for c in checks if not c["ok"]), None)
        steps.append({
            "id": sid, "title": title, "actor": actor, "legit": legit, "story": story,
            "request": f"{res['path']}  X-IBM-Client-Id: {req.client_id}"
                       + (f"  Authorization: Bearer {req.token}" if req.token else ""),
            "status": res["status"], "allowed": res["allowed"],
            "rows": res["rows"], "amount": res["amount"],
            "on_behalf_of": res["on_behalf_of"],
            "control": failed["check"] if failed else None,
            "reason": failed["detail"] if failed else checks[-1]["detail"],
            "checks": checks,
        })
        audit.extend({"scene": sid, **line} for line in integ.audit)

    attacks = [s for s in steps if not s["legit"]]
    legit = [s for s in steps if s["legit"]]
    allowed = [s for s in steps if s["allowed"]]
    return {
        "mode": mode,
        "steps": steps,
        "summary": {
            "legit_served": sum(s["allowed"] for s in legit),
            "legit_total": len(legit),
            "attacks_stopped": sum(not s["allowed"] for s in attacks),
            "attacks_total": len(attacks),
            "records_exposed": sum(s["rows"] for s in attacks if s["allowed"]),
            "money_moved": sum(s["amount"] for s in attacks if s["allowed"]),
            "traced_to_person": sum(1 for s in allowed if s["on_behalf_of"]),
            "allowed_calls": len(allowed),
        },
        "audit": audit,
    }


def both() -> dict:
    return {"apikey": run("apikey"), "verify": run("verify")}
