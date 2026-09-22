# THE WALL STREET — DECISION: Full Macro + Derivatives + Liquidity State (LLM-Last)

## 1) Final Decision (Locked)
We will build **The Wall Street** as a **Market Intelligence Operating System** that models:
- Macro regime (growth/inflation, rates, USD)
- Derivatives regime (vol surface, skew, term structure)
- Liquidity state (risk-on/off, funding stress, breadth/flows)
…and uses this to drive equity (Top10 + Dynamic) decisions.

This is NOT a “10-stock indicator bot”.
This is a **state-based market model** with autonomous discovery capabilities.

---

## 2) Core Product Definition
“The Wall Street continuously ingests multi-source market data, constructs a real-time market state (macro/derivatives/liquidity), auto-generates & validates signals, and only at the end lets an LLM make decisions based on tested evidence.”

**LLM is last. Evidence is first.**

---

## 3) System Philosophy: Autonomous Discovery (but controlled)
We want the system to “solve what matters” by itself.  
That requires a **bounded search space + strict scientific validation**.

### Non-negotiables
- No feature/strategy influences decisions without validation gates.
- No uncontrolled exploration with real capital (paper → gated live).
- All decisions must be reproducible from stored raw data + configs.

---

## 4) High-Level Architecture (LLM-Last)

### L0 — Connectors (extensible forever)
Data sources (examples):
1) **Equities**: OHLCV, intraday bars, corporate actions
2) **Macro**: rates, yield curve, inflation, jobs, FX, commodities
3) **Derivatives / Vol**: VIX family, IV proxies, term structure, skew proxies
4) **Liquidity / Funding**: spreads, stress proxies, breadth, flows proxies
5) **News / Events**: realtime headlines, macro calendar, earnings, filings
6) **Positioning / Flows** (where feasible): 13F, insider, short interest, ETF flows
7) **Optional**: social trend signals (with aggressive spam/credibility filters)

**Important:** Some derivatives/flow datasets are paid/licensed. We will design connectors to support both free proxies and licensed feeds without changing the core.

---

### L1 — Raw Data Lake (immutable)
Store everything raw:
- timestamps, source ids, hashes (dedup), schema version
- replayable history (for forensic + research)

---

### L2 — Canonical Layer (single language)
Everything becomes one of:
- `Event` (news/macro/earnings/filing)
- `Observation` (market measurements)
- `Flow` (positioning/flows)

#### Canonical Event (example)
```json
{
  "ts": "2026-02-22T12:34:56Z",
  "source": "news_vendor",
  "event_type": "macro.cpi_release",
  "entities": ["USD", "SPX", "Rates"],
  "summary": "...",
  "direction": "risk_on|risk_off|mixed|unknown",
  "confidence": 0.82,
  "horizon": "intraday|1w|1m|long",
  "evidence": [{"type":"headline","text":"..."}]
}
L3 — Market State Engine (the heart)

We define a State Vector that represents the market “physics”.

3.1 Macro State (examples)

Rates level: short-end / long-end

Curve shape: 2s10s, 3m10y, term premium proxies

USD strength: DXY regime

Inflation/growth surprise indices (or simplified proxies)

Risk sentiment proxies (VIX, credit spread proxies)

3.2 Derivatives State (examples)

Vol level: VIX + realized vol

Term structure: contango/backwardation signals

Skew / tail risk: put skew proxies

Vol-of-vol proxies

3.3 Liquidity State (examples)

Breadth: adv/dec, highs-lows, % above MAs

Stress proxies: widening spreads, intraday dislocations

Funding proxies: repo-like indicators (or public proxies), liquidity squeeze flags

Flow proxies: ETF flow approximations where possible

Output: state_snapshot(t) (a structured vector with regime labels + confidence)

L4 — Feature Factory (Indicator DSL + feature registry)

Instead of hand-writing indicators, we implement:

Indicator DSL (technical, macro, vol, liquidity)

Feature registry (versioned, reproducible)

Feature combinators (bounded grammar)

Examples:

rsi(close,14)

zscore(returns,60)

curve_slope(2y,10y)

vix_term_structure(vix1m,vix3m)

breadth_pct_above_ma(200)

liquidity_stress_index(...)

L5 — Experiment Engine (scientific gatekeeper)

Every feature/strategy must pass:

walk-forward evaluation

regime split tests (risk-on/off, high/low vol, tightening/easing)

transaction cost + slippage model

leakage tests (timestamp integrity)

stability score (multiple windows)

multiple-testing control (avoid false discovery)

Outputs saved as Alpha Evidence DB:

performance metrics

regime robustness

failure modes

confidence score

L6 — Strategy Builder (bounded search)

Autonomous “system decides what matters” is implemented as:

a bounded strategy grammar:

signals + thresholds + regime filters + risk rules

evolutionary selection / bandit allocation (paper first)

Key: Search is wide but bounded. No infinite free-form guessing.

L7 — LLM Final Brain (decision + synthesis only)

LLM reads:

latest state_snapshot

active validated signals

evidence metrics from Alpha Evidence DB

recent event timeline

risk governor constraints

LLM outputs:

action (buy/sell/hold)

position sizing suggestion

confidence

evidence list (which tests justify it)

“unknown/insufficient” when needed

LLM cannot invent facts; it must cite internal evidence objects.

L8 — Risk Governor (single source of truth)

One centralized risk layer controls both Core and Dynamic engines:

max daily loss

max drawdown

max exposure per symbol/sector

volatility targeting

kill-switch rules
Even in paper, we enforce these to avoid “paper fantasy strategies”.

5) Dual Engines (in parallel, paper)

We run two portfolios under the same risk governor:

Engine A — Core 10 (stability & memory)

fixed large-cap list (stable learning baseline)

deep regime mapping & feature discovery anchor

Engine B — Dynamic Top10 (adaptive flow)

selection = multi-factor score:

liquidity filter

relative strength

volatility expansion

event pressure

refresh = weekly + daily event override

Rule: Feature discovery happens primarily in Core; Dynamic uses validated features + slightly more momentum weight.

6) Paper-to-Live Gating (mandatory)

We do not jump from paper to “autonomous money”.

Stages:

Paper (full automation + strict metrics logging)

Paper with harsher simulated costs & slippage

Micro-capital live (hard limits)

Scale-up only if robustness persists across regimes

7) What “Autonomous” Means Here

Autonomy = the system can:

propose hypotheses (bounded)

validate them (experiment engine)

select winners (meta-allocation)

retire losers (pruning)

adapt to regimes (state engine)

produce decisions (LLM last)

Autonomy ≠ unbounded exploration with real capital.

8) Immediate Next Outputs Required (to implement)

State Vector spec (fields, labels, confidence)

Canonical schemas (Event/Observation/Flow) v1

Indicator DSL function list v1 (macro/vol/liquidity/tech)

Experiment protocol spec (walk-forward, regime splits, costs)

Alpha Evidence DB schema

Risk governor rules v1

Dual engine portfolio rules (Core vs Dynamic)

9) Acceptance Criteria (MVP for this “Full Macro/Derivatives/Liquidity” scope)

MVP is complete when:

State Engine produces daily/hourly regime labels + confidence

At least 50 features exist across tech/macro/vol/liquidity

Experiment engine can rank features + show regime robustness

Dual engines run in paper with unified risk governor

Daily decision report is generated for Core10 + Dynamic10 with evidence references

System can replay and reproduce any day’s decision end-to-end from raw data