"""Refresh the scenario data embedded in architecture.html.

Run `python3 -m apic_demo.export` after changing any scene, so the page and the
Python model never disagree (tests/test_apic_scenario.py checks this).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .money import CURRENCY
from .scenario import both

PAGE = Path(__file__).with_name("architecture.html")
PATTERN = re.compile(r'(<script id="data" type="application/json">)(.*?)(</script>)', re.S)


def main() -> None:
    data = {m: {"steps": r["steps"], "summary": r["summary"]} for m, r in both().items()}
    data["currency"] = CURRENCY
    blob = json.dumps(data, separators=(",", ":"), default=sorted).replace("</", "<\\/")
    html = PAGE.read_text()
    new, n = PATTERN.subn(lambda m: m.group(1) + blob + m.group(3), html)
    if n != 1:
        raise SystemExit("data block not found in architecture.html")
    PAGE.write_text(new)
    print(f"Updated {PAGE.name} ({len(blob):,} bytes of scenario data).")


if __name__ == "__main__":
    main()
