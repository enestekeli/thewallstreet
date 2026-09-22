# SIGNAL REGISTRY
## The Wall Street — Sinyal Mimarisi ve Tasarım Belgesi

> "Sinyal = Piyasa hakkındaki ölçülebilir her gerçek."
> Teknik indikatör değil. Her veri noktası bir sinyal olabilir.

---

## BÖLÜM 1: SINYAL NEDİR

### Genişletilmiş Tanım

```
RSI 73.4                           → Sinyal (technical)
Dark pool'da $50M alım var         → Sinyal (institutional)
NVDA haberleri son 24h negatif     → Sinyal (sentiment)
SPY ile korelasyon koptu           → Sinyal (cross_asset)
Insider 3 gündür satıyor           → Sinyal (institutional)
Opex 2 gün sonra, gamma yüksek    → Sinyal (calendar)
Bid-ask spread normalin 3 katı    → Sinyal (micro_structural)
Forward P/E sektör ortalaması 2x   → Sinyal (fundamental)
```

Hepsi aynı sisteme girer. Hepsi aynı dilde konuşur.

---

## BÖLÜM 2: SİNYAL VERİ YAPISI

Her sinyal, hesaplama sonucunda aşağıdaki standart JSON'ı üretir:

```json
{
  "id": "RSI_divergence_bullish_1h",

  "category": "technical",
  "layer": "derived",
  "data_type": "boolean",

  "value": 1,
  "signal": "BULLISH",
  "strength": 0.74,

  "regime_reliability": {
    "TRENDING_BULL":  0.81,
    "TRENDING_BEAR":  0.44,
    "RANGING":        0.61,
    "HIGH_VOL_CHAOS": 0.29,
    "RECOVERY":       0.71
  },
  "current_reliability": 0.81,

  "decay_function": "linear",
  "decay_params": { "half_life_minutes": 60 },
  "calculated_at": "2025-02-22T14:30:00Z",
  "valid_until": "2025-02-22T16:30:00Z",

  "win_rate_30d": 0.64,
  "win_rate_90d": 0.71,
  "alpha_decay_status": "stable",

  "velocity": 0.12,
  "acceleration": 0.03,

  "correlation_group": ["MACD_cross", "Stoch_RSI_oversold"],
  "redundancy_score": 0.31
}
```

### Alan Açıklamaları

| Alan | Açıklama |
|------|----------|
| `layer` | base / derived / composite |
| `data_type` | ratio_0_100 / score_-1_1 / boolean / absolute / price |
| `strength` | 0.0-1.0 arası sinyal gücü |
| `current_reliability` | Mevcut rejime göre otomatik seçilen güvenilirlik |
| `decay_function` | Sinyalin nasıl bozunduğu (cliff / linear / persistent) |
| `velocity` | Sinyalin değişim hızı (yükseliyor mu düşüyor mu) |
| `acceleration` | Hızın değişimi (ivme kazanıyor mu kaybediyor mu) |
| `redundancy_score` | 0=benzersiz bilgi, 1=başka sinyallerle tamamen örtüşüyor |

---

## BÖLÜM 3: ÜÇ KATMANLI HİYERARŞİ

### Katman A — Base Signals (~150 adet)
Temel ölçüm birimleri. Her biri tek bir şeyi ölçer.
**Mimari:** Kesinlikle Plugin (Python Interface). Veri kalitesi ve format standardı burada zorlanır.

```
technical:
  RSI(period, timeframe)
  MACD(fast, slow, signal, timeframe)
  Bollinger_Bands(period, std, timeframe)
  ATR(period, timeframe)
  EMA(period, timeframe)
  SMA(period, timeframe)
  ADX(period, timeframe)
  Stochastic(k, d, timeframe)
  Williams_R(period, timeframe)
  CCI(period, timeframe)
  ROC(period, timeframe)
  MFI(period, timeframe)
  SuperTrend(period, multiplier)
  Ichimoku(tenkan, kijun, senkou)
  Parabolic_SAR(af, max_af)
  Donchian_Channel(period)
  Keltner_Channel(period, multiplier)
  VWAP(timeframe)
  OBV(timeframe)
  CMF(period, timeframe)

volume:
  Volume_Ratio(current_vs_average, lookback)
  Volume_Trend(period)
  Volume_Profile_POC(timeframe)
  Relative_Volume(timeframe)

volatility:
  IV_Rank(period)
  IV_Percentile(period)
  HV_vs_IV_ratio
  Bollinger_Width(period)

options:
  Put_Call_Ratio(symbol, timeframe)
  Options_Unusual_Activity(symbol)
  Gamma_Exposure(symbol)
  Max_Pain(expiry)
  Options_Skew(symbol)

institutional:
  Dark_Pool_Volume(symbol, hours)
  Dark_Pool_Sentiment(symbol, hours)
  Short_Interest_Ratio(symbol)
  Short_Interest_Change(symbol, days)
  Insider_Activity(symbol, days)
  Institutional_Ownership_Change(symbol)

sentiment:
  News_Sentiment(symbol, hours)
  Social_Sentiment_Reddit(symbol, hours)
  Social_Sentiment_Twitter(symbol, hours)
  Fear_Greed_Index()
  Analyst_Rating_Change(symbol, days)
  Earnings_Surprise_History(symbol)

macro:
  VIX_Level()
  VIX_Change(period)
  SPY_Trend(timeframe)
  QQQ_Trend(timeframe)
  DXY_Level()
  DXY_Trend(timeframe)
  Yield_10Y()
  Yield_Spread_2Y_10Y()
  Sector_Relative_Strength(sector_etf)

calendar:
  Days_To_Earnings(symbol)
  Days_To_FOMC()
  Days_To_Major_Macro_Release()
  Opex_Week_Flag()
  Index_Rebalancing_Flag()

fundamental:
  PE_Ratio(symbol)
  Forward_PE(symbol)
  PE_vs_Sector_Avg(symbol)
  Revenue_Growth_YoY(symbol)
  Earnings_Growth_YoY(symbol)
  Debt_to_Equity(symbol)

micro_structural:
  Bid_Ask_Spread(symbol)
  Bid_Ask_Spread_vs_Average(symbol)
  Order_Book_Imbalance(symbol, depth)
  Market_Depth_Ratio(symbol)

cross_asset:
  Correlation_With_SPY(symbol, period)
  Correlation_With_QQQ(symbol, period)
  Correlation_Change(symbol, benchmark, period)
  Sector_ETF_Momentum(sector)
```

---

### Katman B — Derived Signals (~500 adet)
Base sinyallerin kombinasyonu. **Otomatik türetilir ama kurallı.**

**Türetme Kuralı — data_type uyumu zorunlu:**
```
ratio + ratio     → türetilebilir ✓
score + score     → türetilebilir ✓
ratio + boolean   → türetilebilir ✓
ratio + absolute  → türetilemez  ✗  (anlamsız kombinasyon)
```

**Örnekler:**
```
RSI_Divergence_Bullish:
  RSI düşüyor ama fiyat yükseliyor → Bullish divergence
  data_type: boolean

Multi_TF_RSI_Alignment:
  RSI(1h) ve RSI(1D) aynı yönde mi?
  data_type: score_-1_1

Volume_Confirmation:
  Kırılım var + Hacim ortalamanın 1.5x üstünde
  data_type: boolean

MACD_Histogram_Slope:
  MACD histogram büyüyor mu küçülüyor mu
  data_type: score_-1_1

Bollinger_Squeeze:
  Bant genişliği son 20 günün en darında
  data_type: boolean

News_Price_Divergence:
  Haber pozitif ama fiyat düşüyor → Baskı var
  data_type: score_-1_1

Institutional_Retail_Divergence:
  Dark pool alıyor, sosyal medya satıyor
  → Kurumsal bilgi var mı?
  data_type: score_-1_1
```

---

### Katman C — Composite Signals (~100 adet)
Birden fazla sinyalin tanımladığı "setup" kalıpları. Manuel tanımlanır.

```
Momentum_Setup:
  RSI_oversold + MACD_cross_bullish +
  Volume_surge + Narrative_positive
  → "Momentum giriş kurulumu hazır"

Breakout_Setup:
  Bollinger_Squeeze + Volume_Dry_Up +
  Catalyst_present + Institutional_accumulation
  → "Kırılım öncesi sıkışma"

Institutional_Follow_Setup:
  Dark_pool_large_buy + Price_quiet +
  News_neutral + Short_interest_declining
  → "Kurumsal birikim izleri"

Distribution_Warning:
  Dark_pool_large_sell + Insider_selling +
  RSI_overbought + Narrative_weakening
  → "Dağıtım başlıyor olabilir"

Exhaustion_Setup:
  RSI_extreme + Volume_spike +
  Gap_up + Social_sentiment_extreme
  → "Hareket tükenme noktasında"
```

---

## BÖLÜM 4: BOZUNMA FONKSİYONLARI (Decay Functions)

Her sinyal zamanla geçerliliğini kaybeder ama hepsi aynı hızda değil.

### Cliff Decay — Aniden Biten
```
Kullanım: Kısa vadeli teknik sinyaller
Örnek: 1m RSI, anlık order book imbalance

Etki: ████████░░░░  (5dk sonra sıfır)
Parametre: cliff_after_minutes: 5
```

### Linear Decay — Yavaş Azalan
```
Kullanım: Haber sinyalleri, günlük teknik
Örnek: News_Sentiment, VWAP sapması

Etki: ████▓▓▓░░░░░  (12 saatte sıfıra iner)
Parametre: half_life_minutes: 120
```

### Exponential Decay — Hızlı Başlar, Yavaşlar
```
Kullanım: Orta vadeli momentum sinyalleri
Örnek: Dark pool sentiment, analist değişimi

Etki: ████▓▓░░░░░░  (ilk saatte hızlı, sonra yavaş)
Parametre: decay_constant: 0.1
```

### Persistent — Kalıcı
```
Kullanım: Temel ve kurumsal sinyaller
Örnek: Insider activity, 13F değişimi, Forward PE

Etki: ████████████  (manuel invalidate edilene kadar geçerli)
Parametre: ttl_days: 30
```

---

## BÖLÜM 5: LLM'E GÖNDERİLEN YAPI

Matematik koda, yorum LLM'e. Üç katmanlı input:

### Katman 1: Cluster Scores (Matematik — kod hesaplar)
```json
{
  "momentum_cluster":      +0.76,
  "sentiment_cluster":     -0.41,
  "institutional_cluster": +0.63,
  "macro_cluster":         -0.28,
  "volatility_cluster":    +0.15,
  "fundamental_cluster":   +0.52
}
```

**Cluster Score Formülü:**
```
score = Σ (sinyal.strength × sinyal.current_reliability × sinyal.signal_direction)
        / korelasyon_cezası_uygulandıktan_sonra
```

### Katman 2: Conflict Signals (Çatışmalar — kod tespit eder)
```json
{
  "conflicts": [
    {
      "type": "timeframe_conflict",
      "description": "5m RSI BULLISH ama 1D RSI BEARISH",
      "severity": "medium"
    },
    {
      "type": "smart_dumb_money_conflict",
      "description": "Dark pool alıyor, sosyal medya satıyor — kurumsal bilgi mi?",
      "severity": "high"
    }
  ]
}
```

### Katman 3: Top 5 Güçlü Sinyal (Detay)
```json
{
  "top_signals": [
    { "id": "Dark_Pool_Volume", "signal": "BULLISH", "strength": 0.91 },
    { "id": "Insider_Activity", "signal": "BEARISH", "strength": 0.87 },
    { "id": "RSI_Divergence_Bullish_1h", "signal": "BULLISH", "strength": 0.74 },
    { "id": "News_Sentiment_24h", "signal": "NEUTRAL", "strength": 0.51 },
    { "id": "Gamma_Exposure", "signal": "BEARISH", "strength": 0.48 }
  ]
}
```

---

## BÖLÜM 6: KORELASYON CEZASI

Yüksek korelasyonlu sinyaller yanlış güven üretir. Önleme mekanizması:

```
Her sinyal hesaplanırken:
Correlation_group içindeki diğer sinyaller kontrol edilir.

Eğer group içinde birden fazla sinyal aktifse:
→ En güçlü sinyal tam ağırlıkla sayılır
→ İkinci sinyal: ağırlık × 0.5
→ Üçüncü sinyal: ağırlık × 0.25
→ ...

Örnek:
RSI(14) BULLISH strength: 0.72  → 0.72 × 1.0 = 0.72
RSI(21) BULLISH strength: 0.68  → 0.68 × 0.5 = 0.34
RSI(7)  BULLISH strength: 0.65  → 0.65 × 0.25 = 0.16

"3 RSI onayı var" yanılgısı önlenir.
```

---

## BÖLÜM 7: REJİM BAZLI FİLTRELEME

Her döngüde 10k+ sinyal hesaplanmaz. Sadece ilgili olanlar hesaplanır.

```
Rejim Engine → "TRENDING_BULL" diyor

Registry sorgusu:
SELECT signals WHERE
  regime_reliability['TRENDING_BULL'] > 0.60
  AND redundancy_score < 0.70
  AND valid_until > now()
ORDER BY
  (regime_reliability × strength) DESC
LIMIT 40

→ 40 sinyal seçildi, sadece bunlar hesaplanır
```

**Rejim başına aktif sinyal profili:**
```
TRENDING_BULL:   Momentum, Volume, Cross-asset ağırlıklı
TRENDING_BEAR:   Momentum(short), Institutional, Sentiment ağırlıklı
RANGING:         Mean-reversion, Bollinger, Support/Resistance ağırlıklı
HIGH_VOL_CHAOS:  Macro, VIX, Calendar ağırlıklı (çoğu sinyal devre dışı)
RECOVERY:        Fundamental, Institutional, Oversold ağırlıklı
```

---

## BÖLÜM 8: SİNYAL PERFORMANS TAKİBİ

Her sinyal, canlı sistemde performansı izlenir. Alpha eriyorsa downweight edilir.

```
Her kapanan trade sonrası:
→ O trade'de aktif olan tüm sinyaller güncellenir
→ win_rate_30d rolling window'u kayar
→ alpha_decay_status güncellenir

alpha_decay_status değerleri:
  "stable"    → win rate tutarlı, ağırlık değişmez
  "improving" → son 30 trade'de win rate artıyor, ağırlık artırılır
  "decaying"  → son 30 trade'de win rate düşüyor, uyarı ver
  "dead"      → win rate %45 altı, sinyal devre dışı bırakılır

Dead sinyal → Alpha Evidence DB'ye "ölüm kaydı" yazılır
             → Neden öldü? (regime change? crowded? noise?)
```

---

## BÖLÜM 9: YENİ SİNYAL EKLEME

### Plugin Interface (Katman A için)

```python
class BaseSignal:
    # Zorunlu alanlar
    id: str
    category: str           # Bölüm 10'daki kategori listesinden biri
    layer: str = "base"
    data_type: str          # ratio_0_100 / score_-1_1 / boolean / absolute / price

    # Decay tanımı
    decay_function: str     # cliff / linear / exponential / persistent
    decay_params: dict

    # Korelasyon grubu
    correlation_group: list[str]

    # Rejim güvenilirliği (başlangıç tahmini — sistem zamanla öğrenir)
    regime_reliability: dict

    def calculate(self, data: MarketData) -> SignalOutput:
        """
        Sinyali hesapla ve standart SignalOutput döndür.
        Hiçbir zaman exception fırlatma — hata durumunda NEUTRAL döndür.
        """
        raise NotImplementedError

    def describe(self) -> str:
        """LLM'e bu sinyalin ne ölçtüğünü açıkla."""
        raise NotImplementedError
```

### Otomatik Keşif

```
signals/ klasörü altındaki tüm .py dosyaları
başlangıçta otomatik taranır.

BaseSignal'ı implement eden her sınıf
Registry'ye otomatik eklenir.

Yeni sinyal eklemek = signals/kategori/sinyal_adi.py oluşturmak
```

---

## BÖLÜM 10: KATEGORİ LİSTESİ (Kilitlendi)

| Kategori | Açıklama | Layer |
|----------|----------|-------|
| `technical` | Fiyat bazlı indikatörler | A, B, C |
| `volume` | Hacim bazlı ölçümler | A, B |
| `volatility` | Volatilite ölçümleri | A, B |
| `options` | Options flow, IV, gamma | A, B |
| `institutional` | Dark pool, insider, 13F | A, B, C |
| `sentiment` | Haber, sosyal medya, F&G | A, B |
| `macro` | VIX, SPY, DXY, tahvil | A, B |
| `calendar` | Earnings, FOMC, opex tarihleri | A |
| `fundamental` | P/E, büyüme, değerleme | A, B |
| `micro_structural` | Spread, order book | A |
| `cross_asset` | Hisseler arası korelasyon, sektör | A, B |

---

## BÖLÜM 11: TASARIM KARARLARI (Kilitlendi)

| Karar | Seçilen Yol | Neden |
|-------|-------------|-------|
| Sinyal ekleme | Hibrit (Plugin A, Otomatik B) | Kontrol + esneklik |
| Zaman geçerliliği | Decay Function (4 tip) | TTL'den daha gerçekçi |
| LLM input | B+C (Cluster + Conflict + Top5) | Math koda, yorum LLM'e |
| Korelasyon | Azalan ağırlık cezası | Yanlış güveni önler |
| Performans takibi | Rolling 30/90 günlük win rate | Alpha erozyonunu yakalar |
| Kategori sayısı | 11 kategori | Fundamental + Micro_structural eklendi |
| Filtre mekanizması | Rejim bazlı (max 40 sinyal/döngü) | Latency + bağlam doğruluğu |

---

*Bu belge kilitlenmiştir.*
*Değişiklik için master_architecture.md ile tutarlılık kontrol edilmelidir.*
