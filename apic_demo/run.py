"""Terminal narrator: `python3 -m apic_demo.run` (add --json to dump the transcript)."""

from __future__ import annotations

import json
import sys

from .money import money
from .scenario import both

RED, GREEN, DIM, BOLD, END = "\033[91m", "\033[92m", "\033[2m", "\033[1m", "\033[0m"
TITLES = {
    "apikey": ("API KEY ONLY  (API Connect, no identity provider behind it)", RED),
    "verify": ("API CONNECT + IBM VERIFY  (OAuth, RBAC, ABAC, lifecycle, adaptive access)", GREEN),
}


def narrate(result: dict) -> None:
    title, color = TITLES[result["mode"]]
    print(f"\n{color}{BOLD}{'=' * 76}\n  {title}\n{'=' * 76}{END}\n")
    for i, s in enumerate(result["steps"], 1):
        kind = "work" if s["legit"] else "abuse"
        good = s["allowed"] == s["legit"]
        verdict = f"{GREEN if good else RED}{s['status']} {'ALLOWED' if s['allowed'] else 'DENIED'}{END}"
        print(f"{BOLD}[{i:>2}] {s['title']}{END}  {DIM}({kind}, {s['actor']}){END}")
        print(f"     {DIM}{s['story']}{END}")
        print(f"     -> {verdict}" + (f"  {DIM}by {s['control']}{END}" if s["control"] else ""))
        print(f"        {s['reason']}\n")
    m = result["summary"]
    print(f"{BOLD}Outcome{END}")
    print(f"    Legitimate work served      : {m['legit_served']} / {m['legit_total']}")
    print(f"    Abuse attempts stopped      : {m['attacks_stopped']} / {m['attacks_total']}")
    print(f"    Customer records exposed    : {m['records_exposed']}")
    print(f"    Money moved by abuse        : {money(m['money_moved'])}")
    print(f"    Allowed calls traced to a person: {m['traced_to_person']} / {m['allowed_calls']}\n")


def main(argv: list[str]) -> int:
    r = both()
    if "--json" in argv:
        print(json.dumps(r, indent=1, default=sorted))
        return 0
    narrate(r["apikey"])
    narrate(r["verify"])
    print(f"{BOLD}Same gateway, same apps, same people. The API key says which app. Verify says who, "
          f"with what right, right now.{END}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
