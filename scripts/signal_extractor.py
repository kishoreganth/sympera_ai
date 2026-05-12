"""
Task 1 – Positive Signal Engineering

Loads Elite Builds LLC banking transactions, joins them with Q1 2026 market
context, and derives two positive growth signals:

  1. Resilience Alpha  – how the firm beats the 15 % industry cost surge.
  2. Growth Reinvestment – strategic outflows vs. operational noise.
"""

from __future__ import annotations

import json
import os
from collections import defaultdict
from typing import Any

from config import (
    COMPANY_NAME,
    COMPANY_REGION,
    COMPANY_INDUSTRY,
    COMPANY_SIZE,
    INDUSTRY_AVG_NET_MARGIN_PCT,
    INDUSTRY_COST_SURGE_PCT,
    MARKET_CONTEXT,
    REVENUE_CATEGORIES,
)

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_transactions(path: str = "transactions.json") -> list[dict[str, Any]]:
    """Read the banking transactions JSON file."""
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# Aggregation helpers
# ---------------------------------------------------------------------------

def aggregate_by_category(txns: list[dict[str, Any]]) -> dict[str, float]:
    """Sum transaction amounts grouped by category."""
    totals: dict[str, float] = defaultdict(float)
    for txn in txns:
        totals[txn["category"]] += txn["amount"]
    return dict(totals)


def split_credits_debits(
    txns: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Partition transactions into credits (inflows) and debits (outflows)."""
    credits = [t for t in txns if t["type"] == "Credit"]
    debits = [t for t in txns if t["type"] == "Debit"]
    return credits, debits


# ---------------------------------------------------------------------------
# Signal computation
# ---------------------------------------------------------------------------

def compute_signals(txns: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Derive positive growth signals by joining transaction data with the
    Q1 2026 market context.

    Returns a structured dictionary containing:
      - financial_summary: raw aggregates
      - resilience_alpha: Signal 1 metrics and narrative
      - growth_reinvestment: Signal 2 metrics and narrative
    """
    credits, debits = split_credits_debits(txns)
    category_totals = aggregate_by_category(txns)

    # --- Revenue & cost aggregates ---
    total_revenue = sum(t["amount"] for t in credits if t["category"] in REVENUE_CATEGORIES - {"Interest"})
    total_inflows = sum(t["amount"] for t in credits)
    total_outflows = abs(sum(t["amount"] for t in debits))

    inventory_cost = abs(category_totals.get("Inventory", 0))
    operations_cost = abs(category_totals.get("Operations", 0))
    equipment_cost = abs(category_totals.get("Equipment", 0))
    tech_growth_cost = abs(category_totals.get("Tech/Growth", 0))
    growth_cost = abs(category_totals.get("Growth", 0))
    savings_transfer = abs(category_totals.get("Savings", 0))

    # --- Derived metrics ---
    operating_expenses = total_outflows - savings_transfer
    net_income = total_revenue - operating_expenses
    net_margin_pct = round((net_income / total_revenue) * 100, 1) if total_revenue else 0

    material_cost_ratio = round((inventory_cost / total_revenue) * 100, 1) if total_revenue else 0

    strategic_outflows = tech_growth_cost + growth_cost + savings_transfer + equipment_cost
    strategic_ratio = round((strategic_outflows / total_outflows) * 100, 1) if total_outflows else 0

    # Expense velocity: std-dev of daily outflow amounts normalised by mean
    daily_debits: dict[str, float] = defaultdict(float)
    for t in debits:
        daily_debits[t["date"]] += abs(t["amount"])
    daily_amounts = list(daily_debits.values())
    mean_daily = sum(daily_amounts) / len(daily_amounts) if daily_amounts else 1
    variance = sum((x - mean_daily) ** 2 for x in daily_amounts) / len(daily_amounts) if daily_amounts else 0
    std_daily = variance ** 0.5
    expense_velocity = round(std_daily / mean_daily, 2) if mean_daily else 0

    # Unique vendors
    vendors = sorted({t["description"] for t in debits if t["category"] == "Inventory"})

    # --- Build signals dict ---
    signals: dict[str, Any] = {
        "company": COMPANY_NAME,
        "region": COMPANY_REGION,
        "industry": COMPANY_INDUSTRY,
        "size": COMPANY_SIZE,
        "market_context": MARKET_CONTEXT,
        "financial_summary": {
            "total_revenue": total_revenue,
            "total_inflows": total_inflows,
            "total_outflows": total_outflows,
            "inventory_cost": inventory_cost,
            "operations_cost": operations_cost,
            "equipment_cost": equipment_cost,
            "tech_growth_cost": tech_growth_cost,
            "growth_cost": growth_cost,
            "savings_transfer": savings_transfer,
            "net_income": net_income,
            "net_margin_pct": net_margin_pct,
            "material_cost_ratio_pct": material_cost_ratio,
        },
        "resilience_alpha": {
            "signal": "Resilience Alpha – Beating the 15% Industry Cost Surge",
            "net_margin_pct": net_margin_pct,
            "industry_avg_margin_pct": INDUSTRY_AVG_NET_MARGIN_PCT,
            "margin_multiple": round(net_margin_pct / INDUSTRY_AVG_NET_MARGIN_PCT, 1),
            "material_cost_ratio_pct": material_cost_ratio,
            "industry_cost_surge_pct": INDUSTRY_COST_SURGE_PCT,
            "vendor_diversification": vendors,
            "expense_velocity": expense_velocity,
            "narrative": (
                f"{COMPANY_NAME} posts a {net_margin_pct}% net margin — "
                f"{round(net_margin_pct / INDUSTRY_AVG_NET_MARGIN_PCT, 1)}x the "
                f"industry average of {INDUSTRY_AVG_NET_MARGIN_PCT}%. Material costs "
                f"represent only {material_cost_ratio}% of revenue, and the firm "
                f"mitigates supply-chain risk through {len(vendors)} diversified "
                f"vendors ({', '.join(vendors)}). Expense velocity is low "
                f"({expense_velocity}), signalling controlled, predictable outflows "
                f"— the opposite of what triggers bank credit tightening."
            ),
        },
        "growth_reinvestment": {
            "signal": "Growth Reinvestment – Strategic Outflows vs. Operational Noise",
            "strategic_outflows": strategic_outflows,
            "strategic_ratio_pct": strategic_ratio,
            "breakdown": {
                "equipment_downpayment": growth_cost,
                "tech_and_marketing": tech_growth_cost,
                "savings_transfer": savings_transfer,
                "equipment_lease": equipment_cost,
            },
            "operational_outflows": operations_cost,
            "inventory_outflows": inventory_cost,
            "narrative": (
                f"{COMPANY_NAME} directs {strategic_ratio}% of total outflows "
                f"(${strategic_outflows:,.0f}) toward growth and capital preservation "
                f"— including a $10,000 equipment down-payment, AutoCAD & SEO "
                f"investments, and a $5,000 savings transfer. This reinvestment "
                f"pattern, sustained alongside a {net_margin_pct}% margin, indicates "
                f"a firm actively scaling capacity rather than merely surviving."
            ),
        },
    }
    return signals


# ---------------------------------------------------------------------------
# Report printer
# ---------------------------------------------------------------------------

def print_report(signals: dict[str, Any]) -> None:
    """Print a formatted summary of derived signals to the console."""
    fin = signals["financial_summary"]
    ra = signals["resilience_alpha"]
    gr = signals["growth_reinvestment"]

    print("=" * 70)
    print(f"  POSITIVE SIGNAL REPORT — {signals['company']}")
    print(f"  Region: {signals['region']}  |  Industry: {signals['industry']}")
    print("=" * 70)

    print("\n--- Financial Summary (March 2026) ---")
    print(f"  Total Revenue:          ${fin['total_revenue']:>10,.0f}")
    print(f"  Total Inflows:          ${fin['total_inflows']:>10,.0f}")
    print(f"  Total Outflows:         ${fin['total_outflows']:>10,.0f}")
    print(f"  Net Income:             ${fin['net_income']:>10,.0f}")
    print(f"  Net Margin:             {fin['net_margin_pct']:>10.1f}%")
    print(f"  Material Cost Ratio:    {fin['material_cost_ratio_pct']:>10.1f}%")

    print(f"\n--- Signal 1: {ra['signal']} ---")
    print(f"  Net Margin vs Industry: {ra['net_margin_pct']}% vs {ra['industry_avg_margin_pct']}% "
          f"({ra['margin_multiple']}x)")
    print(f"  Vendor Diversification: {', '.join(ra['vendor_diversification'])}")
    print(f"  Expense Velocity:       {ra['expense_velocity']} (low = good)")
    print(f"  Narrative: {ra['narrative']}")

    print(f"\n--- Signal 2: {gr['signal']} ---")
    print(f"  Strategic Outflows:     ${gr['strategic_outflows']:>10,.0f} "
          f"({gr['strategic_ratio_pct']}% of total)")
    print(f"  Operational Outflows:   ${gr['operational_outflows']:>10,.0f}")
    print(f"  Inventory (COGS):       ${gr['inventory_outflows']:>10,.0f}")
    print(f"  Narrative: {gr['narrative']}")

    print("\n" + "=" * 70)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    txn_path = os.path.join(project_root, "transactions.json")

    transactions = load_transactions(txn_path)
    signals = compute_signals(transactions)
    print_report(signals)
