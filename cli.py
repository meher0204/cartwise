"""Command-line entry point.

  python cli.py --items "2 x Amul Taaza Milk 500ml, Tata Salt 1kg, Eggs 6 pcs, Onion 1kg" --pincode 632001
  python cli.py --file groceries.txt --pincode 632001
  python cli.py --live ...      # uses the real adapters once you've implemented them
"""
from __future__ import annotations

import argparse
import sys

from app.adapters.base import Location
from app.adapters.live import live_adapters
from app.adapters.mock import mock_adapters
from app.compare import compare
from app.normalizer import parse_list


def rupees(x: float) -> str:
    return f"₹{x:,.0f}" if float(x).is_integer() else f"₹{x:,.2f}"


def main() -> int:
    ap = argparse.ArgumentParser(description="Compare quick-commerce cart totals")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--items", help="comma/newline separated list")
    src.add_argument("--file", help="text file, one item per line")
    ap.add_argument("--pincode", required=True)
    ap.add_argument("--live", action="store_true", help="use real adapters instead of mock data")
    args = ap.parse_args()

    text = args.items if args.items else open(args.file, encoding="utf-8").read()
    items = parse_list(text)
    if not items:
        print("No items found.")
        return 1

    adapters = live_adapters() if args.live else mock_adapters()
    if not args.live:
        print("[using MOCK data: prices and fees are fake]\n")

    result = compare(items, adapters, Location(pincode=args.pincode))

    for name, err in result.errors.items():
        print(f"! {name} failed: {err}")
    if not result.carts:
        print("No app returned results.")
        return 1

    print(f"{'App':<11}{'Items':>9}{'Fees':>8}{'Total':>9}   Missing")
    print("-" * 60)
    for c in result.carts:
        missing = ", ".join(m.raw for m in c.missing) or "-"
        print(f"{c.app:<11}{rupees(c.subtotal):>9}{rupees(c.fees):>8}{rupees(c.total):>9}   {missing}")

    best = result.carts[0]
    print()
    if best.complete:
        others = [c for c in result.carts[1:] if c.complete]
        msg = f"Cheapest single app: {best.app} at {rupees(best.total)}"
        if others:
            msg += f" (saves {rupees(others[0].total - best.total)} vs {others[0].app})"
        print(msg)
    else:
        print(f"No app has every item. Closest: {best.app} (missing {len(best.missing)}).")

    if result.split_plan:
        p = result.split_plan
        print(f"\nSplit-order tip: {rupees(p.total)} total, saving {rupees(p.savings_vs_best_single)} more:")
        for c in p.carts:
            lines = ", ".join(f"{m.request.raw} -> {m.product.name} ({rupees(m.line_total)})" for m in c.matches)
            print(f"  {c.app} ({rupees(c.total)} incl. fees): {lines}")

    print("\nItem-level detail:")
    for c in result.carts:
        print(f"  {c.app}")
        for m in c.matches:
            print(f"    {m.request.count} x {m.product.name}  @ {rupees(m.product.price)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
