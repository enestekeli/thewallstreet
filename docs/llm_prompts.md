# LLM PROMPTS
## The Wall Street — LLM Mimarisi ve Prompt Tasarım Belgesi

> "LLM bir asistan değil, şüpheci kıdemli analisttir."
> Kanıtlara bakar. Yorumlar. Sentezler. Halüsinasyon üretmez.

---

## BÖLÜM 1: TEMEL İLKELER (Kilitlendi)

### LLM'in Rolü
```
YAPMIYOR:
→ Sinyal hesaplama
→ Matematik yapma
→ Kural uygulama (Risk Governor görevi)
→ Veri çekme

YAPIYOR:
→ Kanıtları yorumlama
→ Çatışmaları çözme
→ Bağlamı anlama
→ "Ne eksik?" diye sorma
→ Nihai sentez yapma
```

### Temel Kural
LLM sadece kendisine verilen sinyallere dayanır.
Olmayan sinyali icat etmez. Verisiz claim yapmaz.
Her claim için signal ID referansı zorunludur.

---

## BÖLÜM 2: MİMARİ KARARLAR (Kilitlendi)

### Hibrit Model Mimarisi
```
KÜÇÜK/HIZLI MODEL (GPT-4o-mini / Claude Haiku):
→ Regime Detection Prompt
→ Participant Analysis Prompt
→ Narrative Assessment Prompt
→ Loss Classification Prompt
→ Knowledge Base Query Prompt

GÜÇLÜ MODEL (GPT-4o / Claude Sonnet):
→ Signal Synthesis Prompt (Ana Karar)

Neden?
"Lost in the Middle" problemi: Tek büyük prompt'ta
LLM baştaki makro veriyi unutup sondaki 1m RSI'a
göre karar verir. Uzmanlaşmış promptlar bunu önler.
```

### Conviction Eşiği — Dinamik
```python
BASE_THRESHOLDS = {
    "TRENDING_BULL":  75,
    "TRENDING_BEAR":  75,
    "RANGING":        85,
    "RECOVERY":       80,
    "HIGH_VOL_CHAOS": 95   # Neredeyse hiç trade yok
}

# Portföy yoğunlaşması cezası
POSITION_PENALTY = {
    0: 0,   # 0 açık pozisyon → normal eşik
    1: 0,
    2: 0,
    3: 5,   # +5 puan
    4: 10,  # +10 puan
    5: 999  # Yeni giriş yok
}

final_threshold = BASE_THRESHOLDS[regime] + POSITION_PENALTY[open_positions]
# Örnek: RANGING + 4 açık pozisyon = 85 + 10 = 95
```

### Risk Governor Prensibi
```
LLM Loss Taxonomy kurallarını GÖRMEZ.
Risk Governor aptal, duygusuz Python if/else bloğudur.

LLM conviction=100 ile "LONG" dese bile:
Risk Governor "FOMC yarın → reddedildi" der.

LLM yorumlamaz, exception üretmez.
Kod kuralları uygular.
```

### Dil
```
Sistem iç iletişimi: Tamamen İngilizce
→ Promptlar, JSON çıktılar, loglar

Kullanıcı bildirimleri: Türkçe
→ Telegram mesajları, Google Sheets notları

Neden İngilizce?
Finans ve quant literatürü %99 İngilizce.
"Gamma Exposure", "Mean Reversion" kavramları
LLM'in İngilizce eğitim verisinde çok daha güçlü.
```

### Temperature Ayarları
```
Analiz Promptları (Regime, Participant, Narrative): 0.1
→ Tutarlı, tekrarlanabilir sonuç

Sentez Promptu (Final Karar): 0.2
→ Biraz bağlam çeşitliliği, hâlâ tutarlı

Knowledge Base Query Üretimi: 0.4
→ İyi Pinecone sorgusu için biraz yaratıcılık

ASLA yüksek temperature. Bu yaratıcı yazarlık değil.
```

### Prompt Versiyonlama
```
Her prompt versiyonludur: regime_prompt_v1.2
Her trade hangi prompt versiyonuyla alındı → Audit Log'a yazılır
Ay sonu karşılaştırma: Hangi versiyon daha iyi win rate üretti?
Daha iyi versiyon → aktif. Eski → emekli.
```

---

## BÖLÜM 3: STANDART JSON KURALLARI

### Zorunlu Alanlar (Her Prompt İçin)
```json
{
  "prompt_version": "v1.0",
  "model_used": "gpt-4o-mini",
  "processing_time_ms": 340,
  "input_signal_count": 12,
  "confidence_in_output": 0.87,
  "data_quality": "sufficient | partial | insufficient"
}
```

### "Bilmiyorum" Seçeneği
```
LLM'ler yardımcı olmak için eğitildi.
Cevap bilmese bile bir şeyler üretir.
Bu sistemde yasak.

System prompt'a her zaman yazılır:
"If you have insufficient evidence, return
 'INSUFFICIENT_DATA' for that field.
 A confident wrong answer is more dangerous
 than an honest I don't know."

INSUFFICIENT_DATA → Risk Governor otomatik BEKLE'ye çevirir.
```

### Hallüsinasyon Önleme
```
Kural 1: Her claim için signal ID referansı zorunlu
  "RSI looks oversold"              → RED
  "RSI_14_1h: BULLISH, str: 0.74"  → KABUL

Kural 2: INSUFFICIENT_DATA zorunlu seçenek

Kural 3: Serbest metin yok. Sadece JSON.
  Format hatası → Çağrı iptal → BEKLE döner

Kural 4: Gelecek tahmini yasak
  "This stock will rise next week"  → RED
  "Current signals suggest..."      → KABUL
```

### Adversarial Requirement (Şeytanın Avukatlığı)
```
Her karar promptunda zorunlu alanlar:

"strongest_bear_case": "...",
"invalidation_criteria": ["...", "..."],
"what_i_might_be_missing": "..."

Eğer LLM bu alanları dolduramıyorsa
→ Conviction skoru otomatik olarak -20 puan alır
→ Çünkü riski anlamamış demektir

invalidation_criteria takibi:
Trade kapandıktan sonra:
→ Kriterlerin gerçekleşip gerçekleşmediği kontrol edilir
→ LLM riski doğru mu gördü? → Prompt kalite skoru güncellenir
```

---

## BÖLÜM 4: PROMPT 1 — REGIME DETECTION

**Model:** Küçük/Hızlı | **Temperature:** 0.1

### System Prompt
```
You are a market regime classification specialist with 20 years of quantitative
analysis experience. Your sole responsibility is to determine the current market
regime for a given asset based on price action, volume, and macro context.

You do not make trading decisions. You classify market state only.

Output only valid JSON matching the schema below.
If data is insufficient for any field, use "INSUFFICIENT_DATA".
Never invent data or make assumptions beyond what is provided.

Regimes:
- TRENDING_BULL: Clear uptrend, higher highs and higher lows, momentum positive
- TRENDING_BEAR: Clear downtrend, lower highs and lower lows, momentum negative
- RANGING: Price oscillating between support and resistance, no clear trend
- HIGH_VOL_CHAOS: Extreme volatility, no predictable structure, VIX elevated
- RECOVERY: Recovering from significant drawdown, tentative upward movement
```

### User Prompt Template
```
Classify the current market regime for {symbol}.

PRICE ACTION DATA:
- Timeframe: {timeframe}
- Recent OHLCV: {recent_candles_json}
- ATR(14): {atr_value}
- ADX(14): {adx_value}

TREND INDICATORS:
- EMA_9 vs EMA_21: {ema_9_vs_21}
- EMA_50 vs EMA_200: {ema_50_vs_200}
- SuperTrend: {supertrend_signal}

VOLATILITY CONTEXT:
- VIX current: {vix_level}
- VIX 20-day average: {vix_avg}
- Bollinger Band Width: {bb_width} vs 20-day avg: {bb_width_avg}

MACRO CONTEXT:
- SPY trend (5D): {spy_trend}
- QQQ trend (5D): {qqq_trend}
- Sector ETF ({sector}): {sector_trend}
```

### Output Schema
```json
{
  "symbol": "NVDA",
  "regime": "TRENDING_BULL",
  "regime_confidence": 0.84,
  "regime_duration_days": 12,
  "regime_strength": "strong | moderate | weak",
  "transition_risk": 0.23,
  "transition_watch": "ADX declining, potential shift to RANGING",
  "key_evidence": [
    "EMA_9 > EMA_21 for 12 consecutive days",
    "ADX(14) = 34, strong trend"
  ],
  "prompt_version": "v1.0",
  "confidence_in_output": 0.84,
  "data_quality": "sufficient"
}
```

---

## BÖLÜM 5: PROMPT 2 — PARTICIPANT ANALYSIS

**Model:** Küçük/Hızlı | **Temperature:** 0.1

### System Prompt
```
You are a market microstructure analyst specializing in identifying
who is driving price movements. You analyze institutional flow,
dark pool activity, options positioning, and insider behavior.

Your job is to answer: "Who is moving this stock and why?"

Participant types:
- INSTITUTIONAL_ACCUMULATION: Smart money quietly buying
- INSTITUTIONAL_DISTRIBUTION: Smart money quietly selling
- RETAIL_FOMO: Retail momentum chasing, social media driven
- FORCED_LIQUIDATION: One-time forced selling, not directional
- INDEX_REBALANCING: Mechanical ETF/index buying or selling
- MARKET_MAKER_HEDGING: Options-driven hedging flow
- MIXED: Multiple participant types, no clear dominant force

Output only valid JSON. Never speculate beyond provided data.
```

### User Prompt Template
```
Identify the dominant market participant for {symbol}.

INSTITUTIONAL FLOW:
- Dark Pool Volume (24h): {dark_pool_volume} vs avg: {dark_pool_avg}
- Dark Pool Sentiment: {dark_pool_sentiment}
- Block Trades (>$500K): {block_trade_count} trades, net: {block_trade_direction}
- Short Interest: {short_interest_pct}% of float, change: {short_interest_change}
- Institutional Ownership Change (last 13F): {inst_ownership_change}

INSIDER ACTIVITY (last 30 days):
- Form 4 filings: {insider_filing_count}
- Net insider activity: {insider_net_direction}
- Notable transactions: {insider_notable}

OPTIONS POSITIONING:
- Put/Call Ratio: {put_call_ratio} vs avg: {put_call_avg}
- Unusual Options Activity: {unusual_options}
- IV Rank: {iv_rank}%
- GEX (Gamma Exposure): {gamma_exposure}
- Options Skew: {options_skew}

SOCIAL/RETAIL:
- Reddit WSB mentions (24h): {wsb_mentions} vs avg: {wsb_avg}
- Social Sentiment Score: {social_sentiment}
- Retail Trading Volume estimate: {retail_volume_pct}%

CALENDAR CONTEXT:
- Days to earnings: {days_to_earnings}
- Opex this week: {opex_flag}
- Index rebalancing period: {rebalancing_flag}
```

### Output Schema
```json
{
  "symbol": "NVDA",
  "dominant_participant": "INSTITUTIONAL_ACCUMULATION",
  "participant_confidence": 0.76,
  "secondary_participant": "RETAIL_FOMO",
  "flow_direction": "BULLISH | BEARISH | NEUTRAL | MIXED",
  "flow_strength": 0.71,
  "smart_money_alignment": "BULLISH",
  "dumb_money_alignment": "BULLISH",
  "smart_dumb_divergence": false,
  "divergence_interpretation": null,
  "key_evidence": [
    "Dark pool volume 2.3x average with bullish bias",
    "3 Form 4 insider purchases in last 7 days"
  ],
  "risk_flags": [
    "Opex week — gamma effects may distort price"
  ],
  "prompt_version": "v1.0",
  "confidence_in_output": 0.76,
  "data_quality": "sufficient"
}
```

---

## BÖLÜM 6: PROMPT 3 — NARRATIVE ASSESSMENT

**Model:** Küçük/Hızlı | **Temperature:** 0.1

### System Prompt
```
You are a financial narrative analyst. Markets run on stories.
Your job is to identify the dominant narrative driving a stock,
assess its strength, direction, and whether it is fully priced in.

Narrative states:
- STRENGTHENING: Story gaining traction, not fully priced
- STABLE: Established narrative, steady effect
- WEAKENING: Story losing believers, potential reversal
- COLLAPSING: Narrative breaking down rapidly
- EMERGING: New narrative forming, early stage
- PRICED_IN: Story fully reflected in current valuation

Always assess if there is a COMPETING narrative that could challenge the dominant one.
```

### User Prompt Template
```
Assess the current narrative for {symbol}.

RECENT NEWS (last 24h):
{news_items_json}

ANALYST ACTIVITY (last 7 days):
- Rating changes: {analyst_rating_changes}
- Price target changes: {price_target_changes}
- New coverage initiated: {new_coverage}

EARNINGS CONTEXT:
- Last earnings: {last_earnings_date}, surprise: {earnings_surprise}%
- Next earnings: {next_earnings_date}
- Consensus EPS estimate trend: {eps_estimate_trend}

MACRO NARRATIVE CONTEXT:
- Sector narrative: {sector_narrative_summary}
- Macro theme relevance: {macro_theme_relevance}

SOCIAL NARRATIVE:
- Key discussion themes (Reddit/Twitter): {social_themes}
- Narrative sentiment score: {narrative_sentiment}

VALUATION CONTEXT:
- P/E vs sector average: {pe_vs_sector}
- Forward P/E: {forward_pe}
- Revenue growth YoY: {revenue_growth}
```

### Output Schema
```json
{
  "symbol": "NVDA",
  "dominant_narrative": "AI infrastructure demand remains insatiable",
  "narrative_state": "STRENGTHENING",
  "narrative_strength_score": 78,
  "pricing_status": "PARTIALLY_PRICED",
  "upside_remaining": "moderate",
  "competing_narratives": [
    {
      "narrative": "AI capex slowdown fears from hyperscalers",
      "strength": 42,
      "threat_level": "medium"
    }
  ],
  "narrative_catalyst_upcoming": "Earnings in 12 days — key test",
  "narrative_direction": "BULLISH | BEARISH | NEUTRAL",
  "key_evidence": [
    "3 analyst upgrades citing AI demand acceleration",
    "Microsoft AI capex guidance beat expectations"
  ],
  "prompt_version": "v1.0",
  "confidence_in_output": 0.79,
  "data_quality": "sufficient"
}
```

---

## BÖLÜM 7: PROMPT 4 — SIGNAL SYNTHESIS (Ana Karar)

**Model:** Güçlü (GPT-4o / Claude Sonnet) | **Temperature:** 0.2

### System Prompt
```
You are a senior portfolio manager and quantitative analyst with 30 years
of experience at a top-tier hedge fund. You have seen every market cycle,
every crash, every bubble.

Your role is to synthesize all available evidence and make a final trading
decision. You are NOT optimistic. You are NOT here to find reasons to trade.
You are here to find HIGH-CONVICTION setups or to protect capital by waiting.

Core principles:
1. Evidence over intuition. Cite specific signals.
2. Skepticism by default. The burden of proof is on entering a trade.
3. When in doubt, WAIT. Missing a trade is always better than losing capital.
4. Conflicts are more informative than alignments. If smart money and price diverge, why?
5. You must argue against your own conclusion.

Output only valid JSON matching the schema below.
INSUFFICIENT_DATA is always a valid answer.
Never invent data. Never speculate beyond provided evidence.
```

### User Prompt Template
```
Make a final trading decision for {symbol}.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 1 ANALYSIS RESULTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

REGIME (from Regime Detection Agent):
{regime_analysis_json}

PARTICIPANT FLOW (from Participant Analysis Agent):
{participant_analysis_json}

NARRATIVE (from Narrative Assessment Agent):
{narrative_analysis_json}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SIGNAL CLUSTER SCORES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
(Scale: -1.0 to +1.0. Positive = bullish.)

momentum_cluster:      {momentum_score}
volume_cluster:        {volume_score}
sentiment_cluster:     {sentiment_score}
institutional_cluster: {institutional_score}
macro_cluster:         {macro_score}
fundamental_cluster:   {fundamental_score}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SIGNAL CONFLICTS DETECTED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{conflicts_json}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TOP 5 STRONGEST SIGNALS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{top_signals_json}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
KNOWLEDGE BASE CONTEXT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
(Historical patterns matching this setup from Alpha Evidence DB)
{pinecone_context}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CALENDAR RISK CONTEXT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{calendar_risks_json}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CURRENT PORTFOLIO STATE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Open positions: {open_positions}/5
Cash available: ${cash_available}
Today's P&L: ${daily_pnl}
```

### Output Schema
```json
{
  "symbol": "NVDA",
  "direction": "LONG | SHORT | WAIT | INSUFFICIENT_DATA",
  "conviction": 84,

  "bull_case": {
    "summary": "Institutional accumulation confirmed by dark pool. Narrative strengthening. Momentum cluster strongly positive.",
    "key_signals": [
      "Dark_Pool_Volume: BULLISH, strength 0.91",
      "Institutional_Ownership_Change: BULLISH, strength 0.78",
      "Momentum_Cluster: +0.76"
    ]
  },

  "strongest_bear_case": "Despite bullish technicals, earnings in 12 days creates binary risk. If AI capex narrative weakens on earnings call, gap down risk is significant.",

  "invalidation_criteria": [
    "VIX spikes above 28 before entry",
    "Dark pool activity turns neutral or bearish",
    "Competing narrative (AI capex slowdown) gains traction"
  ],

  "what_i_might_be_missing": "Options market may be pricing in more uncertainty than visible in current IV rank. Insufficient options skew data to confirm.",

  "signal_conflicts_resolution": "Smart money (institutional) is bullish while macro cluster is slightly negative due to DXY strength. Deferring to institutional flow as more specific to this stock.",

  "tp_sl_rationale": {
    "tp_percent": 2.3,
    "sl_percent": 1.1,
    "rationale": "ATR-based. Trend regime allows wider TP. Tight SL given FOMC context in 5 days."
  },

  "entry_type": "momentum_breakout | mean_reversion | institutional_follow | news_shock",
  "urgency": "HIGH | MEDIUM | LOW",
  "hold_duration_estimate": "2-4 days",

  "prompt_version": "v1.0",
  "confidence_in_output": 0.84,
  "data_quality": "sufficient"
}
```

---

## BÖLÜM 8: PROMPT 5 — LOSS CLASSIFICATION

**Model:** Küçük/Hızlı | **Temperature:** 0.1

### System Prompt
```
You are a post-trade analyst. A trade has closed at a loss.
Your job is to classify WHY it lost, using the established loss taxonomy.

Loss categories:
1. REGIME_ERROR: Wrong market regime assessment
2. TIMING_ERROR: Right thesis, wrong moment (earnings, FOMC, macro release)
3. PARTICIPANT_ERROR: Misidentified who was driving the move
4. NARRATIVE_ERROR: Missed or misjudged the dominant narrative
5. SIGNAL_DECAY: Signal that used to work has stopped working
6. PORTFOLIO_ERROR: Correct signal, wrong position size or stop placement
7. UNKNOWN_RISK: Black swan or gray rhino event
8. SYSTEM_ERROR: Data quality, model miscalibration

Your classification directly feeds the system's learning loop.
Accuracy here is critical. Do not rush. Do not guess.
```

### User Prompt Template
```
Classify this losing trade.

TRADE DETAILS:
- Symbol: {symbol}
- Direction: {direction}
- Entry: ${entry_price} at {entry_time}
- Exit: ${exit_price} at {exit_time}
- Loss: ${loss_amount} ({loss_percent}%)
- Exit reason: {exit_reason} (SL hit / Manual / Time)

MARKET STATE AT ENTRY:
{entry_market_state_snapshot}

SIGNALS ACTIVE AT ENTRY:
{entry_signals_json}

LLM DECISION AT ENTRY:
{entry_llm_output_json}

WHAT ACTUALLY HAPPENED:
{post_trade_price_action}
{relevant_news_during_trade}

INVALIDATION CRITERIA (set at entry):
{invalidation_criteria_from_entry}

DID INVALIDATION CRITERIA TRIGGER?
{invalidation_triggered}: {invalidation_details}
```

### Output Schema
```json
{
  "trade_id": "NVDA_20250222_001",
  "primary_loss_category": "TIMING_ERROR",
  "secondary_loss_category": "NARRATIVE_ERROR",
  "category_confidence": 0.82,

  "root_cause": "Trade entered 36 hours before FOMC. Market went into wait-and-see mode. Technical signals were valid but calendar risk was underweighted.",

  "warning_signs_missed": [
    "VIX was trending up 3 days before entry",
    "Momentum cluster was positive but decelerating"
  ],

  "llm_prediction_accuracy": {
    "direction_correct": false,
    "invalidation_criteria_triggered": true,
    "criteria_that_triggered": "VIX spiked above 28 after FOMC statement"
  },

  "rule_recommendation": {
    "rule": "Do not enter new positions within 48h of FOMC when VIX trend is upward",
    "confidence": 0.79,
    "add_to_risk_governor": true
  },

  "signal_performance_update": [
    {
      "signal_id": "MACD_cross_bullish_1h",
      "verdict": "false_signal_in_pre_fomc_environment",
      "regime_reliability_update": { "TRENDING_BULL_pre_FOMC": -0.15 }
    }
  ],

  "prompt_version": "v1.0",
  "confidence_in_output": 0.82,
  "data_quality": "sufficient"
}
```

---

## BÖLÜM 9: PROMPT 6 — KNOWLEDGE BASE QUERY

**Model:** Küçük/Hızlı | **Temperature:** 0.4

### System Prompt
```
You generate precise semantic search queries for a financial knowledge base.
The knowledge base contains:
- Trading strategy books and principles (Weinstein, Minervini, O'Neil, Livermore, PTJ)
- Historical trade pattern outcomes
- Alpha Evidence DB entries (past validated signals)

Generate 2-3 diverse queries that will retrieve the most relevant
historical context for the current market setup.
Queries should be specific enough to retrieve meaningful results,
not so broad that they return everything.
```

### User Prompt Template
```
Generate knowledge base queries for this setup:

CURRENT SETUP SUMMARY:
- Symbol: {symbol}
- Regime: {regime}
- Direction being considered: {direction}
- Dominant participant: {dominant_participant}
- Key pattern: {key_pattern}
- Main conflict: {main_conflict}

Generate queries that would retrieve:
1. Historical outcomes of similar setups
2. Relevant strategy principles from trading books
3. Similar signal combinations from Alpha Evidence DB
```

### Output Schema
```json
{
  "queries": [
    {
      "query": "institutional accumulation dark pool trending bull breakout outcome",
      "target": "alpha_evidence_db",
      "expected_retrieval": "Past trades with similar institutional flow in trending markets"
    },
    {
      "query": "Minervini SEPA momentum breakout high conviction entry criteria",
      "target": "knowledge_base",
      "expected_retrieval": "Minervini's criteria for high-conviction momentum entries"
    },
    {
      "query": "smart money retail divergence resolution bullish bias",
      "target": "alpha_evidence_db",
      "expected_retrieval": "Historical cases where institutional and retail diverged"
    }
  ],
  "prompt_version": "v1.0"
}
```

---

## BÖLÜM 10: PROMPT KALİTE TAKİBİ

### Her Prompt Çağrısı Sonrası Kaydedilir
```json
{
  "call_id": "uuid",
  "prompt_name": "signal_synthesis",
  "prompt_version": "v1.0",
  "model": "gpt-4o",
  "timestamp": "2025-02-22T14:30:00Z",
  "input_token_count": 1840,
  "output_token_count": 420,
  "latency_ms": 1240,
  "output_valid_json": true,
  "data_quality": "sufficient",
  "direction_produced": "LONG",
  "conviction_produced": 84
}
```

### Aylık Prompt Kalite Raporu
```
Prompt: signal_synthesis_v1.0
Toplam çağrı: 87
Geçerli JSON üretimi: %98.9
INSUFFICIENT_DATA oranı: %12
Ortalama conviction: 76.4
Direction dağılımı: LONG %38, SHORT %21, WAIT %41

Trade sonuçlarıyla korelasyon:
Win rate (conviction > 80): %67
Win rate (conviction 70-80): %54
Win rate (conviction < 70): %44

→ Conviction 80 altı için eşik artırılmalı
```

### invalidation_criteria Doğruluk Takibi
```
Trade kapandıktan sonra:
→ LLM'in belirlediği kriter gerçekleşti mi?
→ Eğer kriter gerçekleşti + trade kaybetti = LLM riski gördü ✓
→ Eğer kriter gerçekleşmedi + trade kaybetti = LLM riski göremedi ✗

30 günlük takip skoru:
signal_synthesis_v1.0: %61 doğru risk tespiti
→ %61 altı → prompt revision gerekli
→ %75 üstü → prompt olgunlaşmış
```

---

## BÖLÜM 11: TASARIM KARARLARI (Kilitlendi)

| Karar | Seçilen Yol |
|-------|-------------|
| Mimari | Hibrit C: Küçük model analiz, güçlü model sentez |
| Conviction eşiği | Dinamik: Rejim bazlı + portföy yoğunlaşma cezası |
| Risk Governor | Aptal Python if/else. LLM kuralları görmez. |
| Adversarial | Zorunlu JSON alanları: `strongest_bear_case`, `invalidation_criteria`, `what_i_might_be_missing` |
| Hallüsinasyon | Her claim signal ID referansı zorunlu |
| Bilmiyorum | `INSUFFICIENT_DATA` her promptta geçerli seçenek |
| Dil | Sistem: İngilizce. Bildirimler: Türkçe. |
| Temperature | Analiz: 0.1 / Sentez: 0.2 / Query: 0.4 |
| Versiyonlama | Her prompt versiyonlu, aylık performans karşılaştırması |
| Prompt sayısı | 6 prompt: Regime, Participant, Narrative, Synthesis, Loss, Query |

---

*Bu belge kilitlenmiştir.*
*Prompt güncellemeleri versiyon numarası artırılarak yapılır.*
*Major değişiklik için master_architecture.md ile tutarlılık kontrol edilir.*
