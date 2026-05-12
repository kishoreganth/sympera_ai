"""
Task 2 – RAG Dataset Creation & Summarisation

Generates a structured customer-segmentation JSON (< 300 tokens) for a
Retrieval-Augmented Generation system.  Two modes:

  --no-llm   Build the JSON programmatically from computed signals (no API key
             required).  This is the default when OPENAI_API_KEY is not set.

  (default)  Call the OpenAI API with the system prompt defined in config.py
             and let the LLM produce the segmentation from the signals.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

from config import (
    COMPANY_INDUSTRY,
    COMPANY_NAME,
    COMPANY_REGION,
    COMPANY_SIZE,
    MARKET_CONTEXT,
    SYSTEM_PROMPT,
)
from signal_extractor import compute_signals, load_transactions

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "customer_segments.json")


# ---------------------------------------------------------------------------
# Programmatic (no-LLM) fallback
# ---------------------------------------------------------------------------

def build_segments_programmatic(signals: dict[str, Any]) -> dict[str, Any]:
    """Construct the customer-segmentation JSON purely from computed signals."""
    fin = signals["financial_summary"]
    ra = signals["resilience_alpha"]
    gr = signals["growth_reinvestment"]

    return {
        "company": COMPANY_NAME,
        "segment_date": "2026-Q1",
        "segments": {
            "behavioural": {
                "spending_pattern": (
                    f"{gr['strategic_ratio_pct']}% of outflows are growth-oriented; "
                    f"material spend is {fin['material_cost_ratio_pct']}% of revenue."
                ),
                "cash_flow_health": (
                    f"{fin['net_margin_pct']}% net margin vs 4% industry avg "
                    f"({ra['margin_multiple']}x outperformance)."
                ),
                "expense_velocity": f"Low ({ra['expense_velocity']}) — stable, predictable outflows.",
            },
            "demographics": {
                "industry": COMPANY_INDUSTRY,
                "size": COMPANY_SIZE,
                "region": COMPANY_REGION,
                "revenue_tier": f"${fin['total_revenue']:,.0f}/month",
            },
            "psychographics": {
                "growth_mindset": (
                    "Reinvesting in capacity: $10K equipment down-payment, AutoCAD, local SEO."
                ),
                "brand_affinity": "AutoCAD, Intermountain Lumber, Steel Supply Co.",
                "risk_posture": "Conservative — $5K savings transfers, equipment leasing over buying.",
            },
        },
        "positive_signals": [
            (
                f"Resilience Alpha: {fin['net_margin_pct']}% margin despite 15% industry "
                f"cost surge; diversified vendors reduce supply-chain risk."
            ),
            (
                f"Growth Reinvestment: {gr['strategic_ratio_pct']}% of outflows "
                f"(${gr['strategic_outflows']:,.0f}) directed to expansion and savings."
            ),
        ],
        "recommended_products": [
            "Equipment Financing Line",
            "Business Growth Line of Credit",
        ],
    }


# ---------------------------------------------------------------------------
# LLM-based generation
# ---------------------------------------------------------------------------

def build_segments_llm(signals: dict[str, Any]) -> dict[str, Any]:
    """Call OpenAI to generate the segmentation JSON from the signals."""
    try:
        from openai import OpenAI
    except ImportError:
        print("ERROR: openai package not installed. Run: pip install openai")
        sys.exit(1)

    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("WARNING: OPENAI_API_KEY not set — falling back to programmatic mode.")
        return build_segments_programmatic(signals)

    client = OpenAI(api_key=api_key)

    user_message = (
        f"Market Context:\n{MARKET_CONTEXT}\n\n"
        f"Company: {signals['company']}\n"
        f"Region: {signals['region']}\n"
        f"Industry: {signals['industry']}\n"
        f"Size: {signals['size']}\n\n"
        f"Financial Summary (March 2026):\n"
        f"{json.dumps(signals['financial_summary'], indent=2)}\n\n"
        f"Signal 1 — Resilience Alpha:\n{signals['resilience_alpha']['narrative']}\n\n"
        f"Signal 2 — Growth Reinvestment:\n{signals['growth_reinvestment']['narrative']}\n\n"
        f"Vendor diversification: {', '.join(signals['resilience_alpha']['vendor_diversification'])}\n"
        f"Expense velocity: {signals['resilience_alpha']['expense_velocity']}\n"
        f"Key tools/subscriptions: AutoCAD, Local SEO marketing\n"
        f"Savings behaviour: $5,000 internal transfer to savings\n"
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.3,
        max_tokens=400,
    )

    raw = response.choices[0].message.content.strip()

    # Strip markdown fences if the model wraps them
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
    if raw.endswith("```"):
        raw = raw.rsplit("```", 1)[0]

    try:
        segments = json.loads(raw)
    except json.JSONDecodeError:
        print("WARNING: LLM returned invalid JSON — falling back to programmatic mode.")
        print(f"Raw LLM output:\n{raw}")
        return build_segments_programmatic(signals)

    return segments


# ---------------------------------------------------------------------------
# Token estimation
# ---------------------------------------------------------------------------

def estimate_token_count(text: str) -> int:
    """Rough token estimate: ~4 characters per token for English text."""
    return len(text) // 4


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Generate RAG customer-segmentation JSON.")
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Build JSON programmatically without calling the OpenAI API.",
    )
    args = parser.parse_args()

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    txn_path = os.path.join(project_root, "transactions.json")

    transactions = load_transactions(txn_path)
    signals = compute_signals(transactions)

    if args.no_llm:
        print("Mode: programmatic (--no-llm)")
        segments = build_segments_programmatic(signals)
    else:
        print("Mode: LLM-assisted (OpenAI)")
        segments = build_segments_llm(signals)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_json = json.dumps(segments, indent=2, ensure_ascii=False)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as fh:
        fh.write(output_json + "\n")

    token_estimate = estimate_token_count(output_json)
    print(f"\nOutput written to: {OUTPUT_PATH}")
    print(f"Estimated token count: ~{token_estimate} tokens")
    if token_estimate > 300:
        print("WARNING: Output may exceed the 300-token budget. Consider trimming.")
    else:
        print("Token budget: OK (under 300 tokens).")

    print(f"\n{output_json}")


if __name__ == "__main__":
    main()
