"""
Configuration: market context, industry benchmarks, and the LLM system prompt
used for RAG dataset generation (Task 3).
"""

# ---------------------------------------------------------------------------
# Market context  (Q1 2026 Industry Report)
# ---------------------------------------------------------------------------
MARKET_CONTEXT = (
    "Q1 2026 Industry Report: Residential construction costs have surged by "
    "15% due to supply chain volatility. Average net margins for mid-sized "
    "firms have dropped to 4%. Banks are tightening credit for firms showing "
    "high 'Expense Velocity'."
)

# ---------------------------------------------------------------------------
# Industry benchmarks
# ---------------------------------------------------------------------------
INDUSTRY_COST_SURGE_PCT = 15.0        # % increase in raw material costs
INDUSTRY_AVG_NET_MARGIN_PCT = 4.0     # average net margin for mid-sized firms
EXPENSE_VELOCITY_THRESHOLD = 0.70     # ratio above which velocity is "high"

# ---------------------------------------------------------------------------
# Company metadata (known from the scenario)
# ---------------------------------------------------------------------------
COMPANY_NAME = "Elite Builds LLC"
COMPANY_REGION = "Utah"
COMPANY_INDUSTRY = "Construction – Residential"
COMPANY_SIZE = "Small (< 50 employees)"

# ---------------------------------------------------------------------------
# Category → classification mapping for signal derivation
# ---------------------------------------------------------------------------
STRATEGIC_CATEGORIES = {"Tech/Growth", "Growth", "Savings", "Equipment"}
OPERATIONAL_CATEGORIES = {"Operations"}
INVENTORY_CATEGORIES = {"Inventory"}
REVENUE_CATEGORIES = {"Revenue", "Interest"}

# ---------------------------------------------------------------------------
# System prompt for RAG summarisation (Task 3)
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """\
You are a Senior Banking Analyst at a commercial bank specialising in \
small-business relationship management. Your task is to produce a concise \
customer-segmentation JSON object that a Retrieval-Augmented Generation (RAG) \
system will index for Relationship Managers.

PERSONA CONSTRAINTS:
- Write from the perspective of an analyst preparing an internal briefing.
- Tone: professional, data-driven, action-oriented.
- Avoid jargon the RM would not know; keep language clear and direct.

FORMAT CONSTRAINTS:
- Output ONLY valid JSON (no markdown fences, no commentary).
- The entire JSON must be under 300 tokens.
- Use the exact key structure provided below.

REQUIRED JSON SCHEMA:
{
  "company": "<company name>",
  "segment_date": "<YYYY-QN>",
  "segments": {
    "behavioural": {
      "spending_pattern": "<1-sentence summary of spending behaviour>",
      "cash_flow_health": "<1-sentence summary>",
      "expense_velocity": "<Low | Medium | High + brief reason>"
    },
    "demographics": {
      "industry": "<industry vertical>",
      "size": "<company size tier>",
      "region": "<geography>",
      "revenue_tier": "<monthly revenue band>"
    },
    "psychographics": {
      "growth_mindset": "<1-sentence on investment orientation>",
      "brand_affinity": "<tools/vendors that reveal preferences>",
      "risk_posture": "<Conservative | Moderate | Aggressive + reason>"
    }
  },
  "positive_signals": ["<signal 1>", "<signal 2>"],
  "recommended_products": ["<product 1>", "<product 2>"]
}

CONTENT GUIDANCE:
- Ground every claim in the transaction data and market context provided.
- Highlight how this firm outperforms the industry benchmarks.
- Recommended products must be specific banking products justified by the data.
"""
