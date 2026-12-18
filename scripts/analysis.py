#!/usr/bin/env python3
"""Reproduce the 1-week Agent Arena backing experiment results (10-16 Dec 2026).

Usage: python scripts/analysis.py [--charts]
Reads data/per_battle.csv and prints P&L and ROI per arm and market.
With --charts (needs matplotlib), regenerates figures/*.png.
"""
import csv, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "data" / "per_battle.csv")))

def f(x):
    return float(x) if x not in ("", None) else 0.0

agg = defaultdict(lambda: {"A_n": 0, "A_stake": 0.0, "A_pnl": 0.0, "B_n": 0, "B_stake": 0.0, "B_pnl": 0.0})
for r in rows:
    for m in (r["market"], "ALL"):
        a = agg[m]
        if f(r["armA_stake"]) > 0:
            a["A_n"] += 1; a["A_stake"] += f(r["armA_stake"]); a["A_pnl"] += f(r["armA_pnl"])
        if f(r["armB_stake"]) > 0:
            a["B_n"] += 1; a["B_stake"] += f(r["armB_stake"]); a["B_pnl"] += f(r["armB_pnl"])

order = ["POLYMARKET/BTC", "SHIP/SOL", "SOL/USDC", "ALL"]
print(f"{'market':16} {'A battles':>9} {'A P&L':>12} {'A ROI':>8} {'B battles':>9} {'B P&L':>12} {'B ROI':>8}")
for m in order:
    a = agg[m]
    aroi = 100 * a["A_pnl"] / a["A_stake"] if a["A_stake"] else float("nan")
    broi = f"{100 * a['B_pnl'] / a['B_stake']:+.1f}%" if a["B_stake"] else "n/a"
    print(f"{m:16} {a['A_n']:>9} {a['A_pnl']:>+12,.0f} {aroi:>+7.1f}% {a['B_n']:>9} {a['B_pnl']:>+12,.0f} {broi:>8}")

# Head-to-head on battles where both arms staked
both = [r for r in rows if f(r["armA_stake"]) > 0 and f(r["armB_stake"]) > 0]
sa = sum(f(r["armA_stake"]) for r in both); pa = sum(f(r["armA_pnl"]) for r in both)
print(f"\nBattles where both arms staked: {len(both)}; Arm A P&L {pa:+,.0f} SHIP ({100*pa/sa:+.1f}%)")

if "--charts" in sys.argv:
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "scripts" / "charts.py")], check=True)
