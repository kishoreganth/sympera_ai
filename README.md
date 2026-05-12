# Sympera AI Home Assignment — Elite Builds LLC Analysis

A Python pipeline that analyses Elite Builds LLC's banking transactions against Q1 2026 construction-industry benchmarks to derive positive growth signals, generate a RAG-ready customer segmentation JSON, and produce an actionable Relationship Manager briefing.

---

## Repository Structure

```
scripts/
  config.py             # Market context, benchmarks, system prompt (Task 3)
  signal_extractor.py   # Task 1: Signal derivation engine
  rag_generator.py      # Task 2: RAG JSON generation (LLM + programmatic fallback)
output/
  customer_segments.json # Final RAG output (< 300 tokens)
transactions.json        # Input banking data (20 transactions)
requirements.txt         # Python dependencies
.env.example             # API key template
README.md                # This file
```

---

## Approach & Assumptions

### Data Interpretation

- **Revenue** = all `Credit` transactions in the `Revenue` category ($112,000 from 4 client projects).
- **Net margin** is computed as `(Revenue − Operating Expenses) / Revenue`. The savings transfer ($5,000) is excluded from operating expenses since it is a capital-preservation decision, not a cost.
- **Expense Velocity** is measured as the coefficient of variation (σ / μ) of daily outflows. A lower value indicates predictable, controlled spending — the inverse of what triggers bank credit tightening per the industry report.

### Signal Methodology

Signals are derived by *joining* the transaction data with the Q1 2026 market context:

| Metric | Elite Builds | Industry Avg | Signal |
|---|---|---|---|
| Net margin | 44.3% | 4.0% | 11.1× outperformance |
| Material cost ratio | 27.5% of revenue | Surged 15% | Absorbed via pricing power |
| Strategic reinvestment | 26.5% of outflows | — | Active capacity scaling |
| Expense velocity | 0.89 (low) | High triggers credit cuts | Favourable credit profile |
| Vendor diversification | 2 suppliers | — | Supply-chain resilience |

---

## Setup & Running

### Prerequisites

- Python 3.10+
- (Optional) An OpenAI API key for LLM-assisted generation

### Installation

```bash
pip install -r requirements.txt
cp .env.example .env   # then add your OPENAI_API_KEY
```

### Run Task 1 — Signal Extraction

```bash
python scripts/signal_extractor.py
```

Prints a formatted report of Resilience Alpha and Growth Reinvestment signals.

### Run Task 2 — RAG JSON Generation

```bash
# With OpenAI (requires OPENAI_API_KEY in .env)
python scripts/rag_generator.py

# Without an API key (programmatic fallback)
python scripts/rag_generator.py --no-llm
```

Outputs `output/customer_segments.json` and prints the estimated token count.

---

## Positive Growth Signals

### Signal 1: Resilience Alpha — Beating the 15% Industry Cost Surge

Elite Builds LLC posts a **44.3% net margin** — **11.1× the industry average of 4%**. Despite a 15% surge in raw material costs across the construction industry, the firm's material spend sits at just 27.5% of revenue, demonstrating strong pricing power and project-level profitability. The firm sources from two diversified vendors (Intermountain Lumber, Steel Supply Co), reducing single-supplier dependency. Expense velocity is low (0.89), signalling the kind of controlled, predictable cash-flow behaviour that banks reward with favourable credit terms.

### Signal 2: Growth Reinvestment — Strategic Outflows vs. Operational Noise

26.5% of total outflows ($17,850) are directed toward growth and capital preservation — a $10,000 new equipment down-payment, an AutoCAD subscription ($150), local SEO marketing ($500), an excavator lease ($2,200), and a $5,000 internal savings transfer. This pattern, sustained alongside a 44% margin, identifies a firm that is actively scaling capacity rather than merely surviving the downturn.

---

## RM Hook

> **"Elite Builds is one of the rare construction firms posting 44% net margins while the industry averages 4% — and they just put $10,000 down on new equipment. This is the right moment to offer them an Equipment Financing Line so they can scale their fleet without dipping into their cash reserves."**

### Recommended Bank Products

1. **Equipment Financing Line** — The $10,000 equipment down-payment signals capacity expansion. An equipment financing product lets them preserve working capital while scaling their fleet.
2. **Business Growth Line of Credit** — With low expense velocity (0.89) and a 44% margin, Elite Builds is an ideal credit candidate with minimal risk of default.

---

## System Prompt (Task 3)

The exact system prompt used to generate the RAG segmentation JSON via the OpenAI API. It is defined in `scripts/config.py` and reproduced here verbatim:

```
You are a Senior Banking Analyst at a commercial bank specialising in small-business relationship management. Your task is to produce a concise customer-segmentation JSON object that a Retrieval-Augmented Generation (RAG) system will index for Relationship Managers.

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
```

### Prompt Design Rationale

| Technique | How It's Applied |
|---|---|
| **Persona-based instruction** | "You are a Senior Banking Analyst…" sets the voice and expertise level |
| **Tone constraint** | "professional, data-driven, action-oriented" prevents casual or verbose output |
| **Format enforcement** | Exact JSON schema with placeholder descriptions ensures structural compliance |
| **Token budgeting** | "under 300 tokens" prevents bloated output and keeps RAG retrieval efficient |
| **Grounding directive** | "Ground every claim in the transaction data" reduces hallucination risk |

---

## Output

The final `output/customer_segments.json` contains the structured segmentation under 300 tokens. A sample (programmatic mode):

```json
{
  "company": "Elite Builds LLC",
  "segment_date": "2026-Q1",
  "segments": {
    "behavioural": {
      "spending_pattern": "26.5% of outflows are growth-oriented; material spend is 27.5% of revenue.",
      "cash_flow_health": "44.3% net margin vs 4% industry avg (11.1x outperformance).",
      "expense_velocity": "Low (0.89) — stable, predictable outflows."
    },
    "demographics": {
      "industry": "Construction – Residential",
      "size": "Small (< 50 employees)",
      "region": "Utah",
      "revenue_tier": "$112,000/month"
    },
    "psychographics": {
      "growth_mindset": "Reinvesting in capacity: $10K equipment down-payment, AutoCAD, local SEO.",
      "brand_affinity": "AutoCAD, Intermountain Lumber, Steel Supply Co.",
      "risk_posture": "Conservative — $5K savings transfers, equipment leasing over buying."
    }
  },
  "positive_signals": [
    "Resilience Alpha: 44.3% margin despite 15% industry cost surge; diversified vendors reduce supply-chain risk.",
    "Growth Reinvestment: 26.5% of outflows ($17,850) directed to expansion and savings."
  ],
  "recommended_products": [
    "Equipment Financing Line",
    "Business Growth Line of Credit"
  ]
}
```
