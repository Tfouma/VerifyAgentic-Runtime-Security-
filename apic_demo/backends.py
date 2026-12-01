"""Simulated integration tier and backends (fictional data, in memory).

`Integration` stands in for the webMethods / App Connect flows behind the
gateway: it uses connectors to reach a CRM database and a payments system and
writes an audit line for every call, recording whoever the gateway says the
call is on behalf of.
"""

from __future__ import annotations

from dataclasses import dataclass, field

CUSTOMERS = [
    {"id": "C-101", "name": "Emilie Tremblay", "region": "CA"},
    {"id": "C-102", "name": "Arjun Singh", "region": "CA"},
    {"id": "C-103", "name": "Sofia Marino", "region": "CA"},
    {"id": "C-201", "name": "Grace Okafor", "region": "US"},
    {"id": "C-202", "name": "Daniel Price", "region": "US"},
    {"id": "C-204", "name": "Maya Chen", "region": "US"},
]


@dataclass
class Integration:
    crm: dict[str, dict] = field(default_factory=lambda: {c["id"]: dict(c) for c in CUSTOMERS})
    refunds: list[dict] = field(default_factory=list)
    audit: list[dict] = field(default_factory=list)

    def region_of(self, customer_id: str) -> str | None:
        rec = self.crm.get(customer_id)
        return rec["region"] if rec else None

    def invoke(self, op: str, params: dict, identity: dict) -> dict:
        if op == "customers.read":
            rows = [self.crm[params["id"]]]
        elif op == "customers.export":
            rows = list(self.crm.values())
        elif op == "payments.refund":
            self.refunds.append({"customer": params["customer"], "amount": params["amount"],
                                 "to": params["to"]})
            rows = []
        else:
            raise ValueError(op)
        self.audit.append({"op": op, "params": params, **identity})
        return {"rows": len(rows), "amount": params.get("amount", 0) if op == "payments.refund" else 0}
