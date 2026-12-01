"""Currency for every amount in the demo. Change CURRENCY to "USD" for a US audience,
then run `python3 -m apic_demo.export` to refresh the architecture page."""

CURRENCY = "CAD"


def money(n: int) -> str:
    return f"${n:,} {CURRENCY}"
