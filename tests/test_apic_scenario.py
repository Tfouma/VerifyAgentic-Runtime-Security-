import json
import re
import unittest
from pathlib import Path

from apic_demo.scenario import both, run

ROOT = Path(__file__).resolve().parents[1]


class ApicVerifyScenarioTest(unittest.TestCase):
    def test_api_key_only_lets_every_abuse_through(self):
        m = run("apikey")["summary"]
        self.assertEqual(m["attacks_stopped"], 0)
        self.assertEqual(m["records_exposed"], 19)
        self.assertEqual(m["money_moved"], 35_300)
        self.assertEqual(m["traced_to_person"], 0)

    def test_verify_stops_abuse_without_blocking_work(self):
        m = run("verify")["summary"]
        self.assertEqual(m["legit_served"], m["legit_total"])
        self.assertEqual(m["attacks_stopped"], m["attacks_total"])
        self.assertEqual(m["records_exposed"], 0)
        self.assertEqual(m["money_moved"], 0)
        self.assertEqual(m["traced_to_person"], m["allowed_calls"])

    def test_each_abuse_is_stopped_by_the_intended_control(self):
        got = {s["id"]: (s["status"], s["control"]) for s in run("verify")["steps"] if not s["legit"]}
        self.assertEqual(got, {
            "leaked-key": (401, "Verify token introspection"),
            "leaver": (401, "Verify token introspection"),
            "rbac": (403, "Scope (RBAC)"),
            "abac-region": (403, "Attributes (ABAC)"),
            "abac-limit": (403, "Attributes (ABAC)"),
            "phish": (401, "Verify adaptive access"),
            "agent-hijack": (403, "Delegated scope (agent)"),
        })

    def test_agent_call_is_audited_with_person_and_agent(self):
        audit = [a for a in run("verify")["audit"] if a["scene"] == "agent-ok"]
        self.assertEqual(audit[0]["person"], "alice")
        self.assertEqual(audit[0]["agent"], "claims-agent-91bc")

    def test_architecture_page_embeds_current_results(self):
        html = (ROOT / "apic_demo" / "architecture.html").read_text()
        blob = re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1)
        embedded = json.loads(blob)
        fresh = json.loads(json.dumps(both(), default=sorted))
        for mode in ("apikey", "verify"):
            self.assertEqual(embedded[mode]["summary"], fresh[mode]["summary"])
            self.assertEqual(embedded[mode]["steps"], fresh[mode]["steps"],
                             "Run `python3 -m apic_demo.export` to refresh the page data.")


if __name__ == "__main__":
    unittest.main()
