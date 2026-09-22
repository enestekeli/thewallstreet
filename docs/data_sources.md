# VERİ KAYNAKLARI
## The Wall Street — API Listesi, Frekanslar ve Kapsam Belgesi

> Bu belge, sistemin hangi veriye nereden, nasıl ulaştığını tanımlar.
> Her sinyal bir veri kaynağına bağlıdır. Kaynak yoksa sinyal yok.

---

## BÖLÜM 1: KAYNAK HARİTASI

### Kapsam Özeti

| Sinyal Kategorisi | Kaynak(lar) | Kapsam | Durum |
|---|---|---|---|
| Teknik indikatörler (RSI, MACD, BB...) | Alpaca Bars | %100 | ✅ Hazır |
| Hacim sinyalleri | Alpaca Bars | %100 | ✅ Hazır |
| Makro (VIX, SPY, QQQ, DXY) | Alpaca Bars | %100 | ✅ Hazır |
| Tahvil yield (10Y, 2Y, spread) | FRED API | %100 | 🔧 Entegre edilecek |
| Ekonomik takvim (FOMC, CPI, NFP) | Finnhub | %100 | 🔧 Entegre edilecek |
| Earnings takvimi + surprise | Finnhub | %100 | 🔧 Entegre edilecek |
| Analist rating + fiyat hedefi | Finnhub | %100 | 🔧 Entegre edilecek |
| Haber akışı | Alpaca News + Finnhub | %90 | 🔧 Finnhub eklenecek |
| Insider activity (Form 4) | SEC EDGAR | %100 | 🔧 Entegre edilecek |
| Kurumsal pozisyon (13F) | SEC EDGAR | %100 | 🔧 Entegre edilecek |
| Fundamental (P/E, growth...) | Finnhub + yfinance | %90 | 🔧 Entegre edilecek |
| Reddit sentiment | Reddit PRAW | %100 | 🔧 Entegre edilecek |
| Dark pool (T+1 gecikmeli) | FINRA ATS | %60 | 🔧 Entegre edilecek |
| Options (IV, GEX, put/call...) | — | %0 | ❌ Kaynak yok |
| Twitter/X sentiment | — | %0 | ❌ Atlandı (maliyet) |
| Dark pool (gerçek zamanlı) | — | %0 | ❌ Kaynak yok |

---

## BÖLÜM 2: KAYNAKLAR — DETAY

---

### KAYNAK 1: Alpaca Markets

**Tip:** Ücretsiz (broker hesabı ile)
**Kullanım:** Tüm fiyat verisi, gerçek zamanlı akış, haber akışı

#### 2.1 Bars API (OHLCV)
```
Endpoint: https://data.alpaca.markets/v2/stocks/{symbol}/bars
Parametreler: timeframe (1Min/5Min/15Min/1Hour/1Day), start, end, limit
Format: JSON
```

**Çekilen timeframe'ler:**

| Timeframe | Kullanım | Frekans |
|---|---|---|
| 1m | Scalp sinyalleri, anlık momentum | Her döngüde |
| 5m | Kısa vadeli teknik | Her döngüde |
| 15m | Orta vadeli teknik | Her döngüde |
| 1h | Trend teyidi | Her döngüde |
| 1D | Büyük resim, üst timeframe | Her döngüde |

**Çekilen semboller:**
- Trade edilenler: NVDA, AMD, AAPL, MSFT, AMZN, META, TSLA, PLTR, GOOGL, COIN
- Makro takip: SPY, QQQ, VIX, XLK, XLF, XLE, XLV, XLI

#### 2.2 WebSocket (Gerçek Zamanlı)
```
Endpoint: wss://stream.data.alpaca.markets/v2/iex
Veri: trades, quotes, order book (bid/ask spread, depth)
```

**Kullanılan sinyaller:**
- `Bid_Ask_Spread` → anlık spread
- `Bid_Ask_Spread_vs_Average` → normalden sapma
- `Order_Book_Imbalance` → alım/satım baskısı

#### 2.3 News API
```
Endpoint: https://data.alpaca.markets/v1beta1/news
Parametreler: symbols, start, end, limit (max 50)
Format: JSON — başlık, içerik, kaynak, yayın zamanı
```

**Kısıt:** Makale başına içerik kırpılıyor (tam metin yok). Sentiment hesabı başlık + özet üzerinden yapılır.

**Rate limit:** Ücretsiz tier — 200 istek/dakika

---

### KAYNAK 2: FRED API (Federal Reserve Economic Data)

**Tip:** Ücretsiz — API key gerekli (kayıt: fred.stlouisfed.org)
**Kullanım:** Tahvil yield, makro göstergeler
**Rate limit:** 120 istek/dakika

```
Endpoint: https://api.stlouisfed.org/fred/series/observations
Parametreler: series_id, api_key, observation_start, file_type=json
```

#### Kullanılan Seriler

| FRED Series ID | Açıklama | Frekans | Sinyal |
|---|---|---|---|
| `DGS10` | 10Y ABD Tahvil Yield | Günlük | `Yield_10Y` |
| `DGS2` | 2Y ABD Tahvil Yield | Günlük | `Yield_Spread_2Y_10Y` |
| `DTWEXBGS` | DXY (Dolar Endeksi) | Günlük | `DXY_Level`, `DXY_Trend` |
| `FEDFUNDS` | Fed Funds Rate | Aylık | Bağlam |
| `T10Y2Y` | 2Y-10Y Spread (hesaplı) | Günlük | `Yield_Spread_2Y_10Y` |

**Güncelleme:** Günlük. Sabah döngüsünde bir kez çekilir, gün boyunca cache'lenir.

---

### KAYNAK 3: Finnhub

**Tip:** Ücretsiz tier — API key gerekli (kayıt: finnhub.io)
**Rate limit:** 60 istek/dakika (ücretsiz tier)
**Base URL:** `https://finnhub.io/api/v1/`

#### 3.1 Analist Değişimleri
```
Endpoint: /stock/recommendation?symbol={symbol}&token={key}
Güncelleme: Gerçek zamanlıya yakın (yeni rating = anında)
Format: JSON — dönem, buy/hold/sell sayıları
```
→ `Analyst_Rating_Change` sinyali

#### 3.2 Fiyat Hedefi
```
Endpoint: /stock/price-target?symbol={symbol}&token={key}
Format: JSON — ortalama hedef, yüksek, düşük, analist sayısı
```
→ Narrative Assessment promptuna giriş

#### 3.3 Earnings Takvimi + Surprise
```
Endpoint: /calendar/earnings?from={date}&to={date}&token={key}
Endpoint: /stock/earnings?symbol={symbol}&token={key}
Format: JSON — tarih, EPS tahmini, gerçekleşen, sürpriz %
```
→ `Days_To_Earnings`, `Earnings_Surprise_History` sinyalleri
→ `calendar_risks` LLM inputuna beslenir

#### 3.4 Ekonomik Takvim
```
Endpoint: /calendar/economic?from={date}&to={date}&token={key}
Format: JSON — etkinlik adı, tarih, önem seviyesi (high/medium/low)
```

**Takip edilen etkinlikler:**

| Etkinlik | FOMC | CPI | NFP | GDP | PCE | ISM |
|---|---|---|---|---|---|---|
| Önem | HIGH | HIGH | HIGH | HIGH | HIGH | MEDIUM |

→ `Days_To_FOMC`, `Days_To_Major_Macro_Release` sinyalleri

#### 3.5 Haber Sentiment
```
Endpoint: /news-sentiment?symbol={symbol}&token={key}
Format: JSON — bullish/bearish skoru, buzz (mention yoğunluğu)
```
→ `News_Sentiment` sinyalini Alpaca News ile birleştirir

#### 3.6 Temel Finansal Veriler
```
Endpoint: /stock/metric?symbol={symbol}&metric=all&token={key}
```

**Çekilen metrikler:**

| Alan | Sinyal |
|---|---|
| `peBasicExclExtraTTM` | `PE_Ratio` |
| `peForward` | `Forward_PE` |
| `revenueGrowthTTMYoy` | `Revenue_Growth_YoY` |
| `epsGrowthTTMYoy` | `Earnings_Growth_YoY` |
| `totalDebt/totalEquityAnnual` | `Debt_to_Equity` |

**Güncelleme:** Günlük. Sabah döngüsünde bir kez çekilir.

#### 3.7 Rate Limit Yönetimi

60 istek/dakika limiti aşılmaması için:
```
Finnhub çağrıları sıralı yapılır (paralel değil)
Her çağrı arasında minimum 1 saniye beklenir
Günlük veriler sabah 09:00'da toplu çekilir, cache'lenir
Döngü başına yalnızca gerçek zamanlı sinyaller yeniden çekilir
```

---

### KAYNAK 4: SEC EDGAR

**Tip:** Tamamen ücretsiz — kayıt gerekmez
**Kullanım:** Insider activity (Form 4), kurumsal pozisyonlar (13F)
**Rate limit:** 10 istek/saniye (User-Agent header zorunlu)

```python
headers = {"User-Agent": "TheWallStreet contact@example.com"}
```

#### 4.1 Form 4 — Insider Activity
```
Arama: https://efts.sec.gov/LATEST/search-index?q=%22{symbol}%22&dateRange=custom
         &startdt={date}&enddt={date}&forms=4
Full text: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany
           &CIK={cik}&type=4&dateb=&owner=include&count=40&output=atom
```

**Parse edilen alanlar:**
- İşlem tarihi
- İşlem tipi (P=alım, S=satım)
- Hisse adedi ve fiyatı
- İşlemi yapan kişinin rolü (CEO, CFO, Director...)

**Güncelleme:** Şirketler işlemden 2 iş günü içinde bildirmek zorunda.
→ `Insider_Activity` sinyali: Son 30 günün net alım/satım yönü

#### 4.2 Form 13F — Kurumsal Pozisyonlar
```
Endpoint: https://data.sec.gov/submissions/CIK{cik}.json
Dosya: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany
       &CIK={cik}&type=13F&dateb=&owner=include&count=10
```

**Kısıt:** Çeyreklik dosyalama. En güncel veri ~45 gün gecikmeli.
→ `Institutional_Ownership_Change` sinyali: Çeyrek bazında net değişim

---

### KAYNAK 5: Reddit PRAW

**Tip:** Ücretsiz — Reddit API key gerekli (kayıt: reddit.com/prefs/apps)
**Rate limit:** 60 istek/dakika

```python
import praw
reddit = praw.Reddit(
    client_id="...",
    client_secret="...",
    user_agent="TheWallStreet/1.0"
)
```

#### Takip Edilen Subredditler

| Subreddit | İçerik | Ağırlık |
|---|---|---|
| `wallstreetbets` | Retail spekülatif akış | Yüksek |
| `stocks` | Genel hisse tartışması | Orta |
| `investing` | Uzun vadeli, daha sakin | Düşük |
| `options` | Options stratejileri | Orta |

#### Çekilen Veri
```python
# Son 24 saatteki mention sayısı
submissions = reddit.subreddit("wallstreetbets").search(
    query=symbol, time_filter="day", limit=100
)
```

**Hesaplanan metrikler:**
- 24 saatteki mention sayısı
- Mention sayısının 7 günlük ortalamasına oranı (z-score)
- Upvote/downvote oranından yaklaşık sentiment

→ `Social_Sentiment_Reddit` sinyali
→ Participant Analysis'te "Retail FOMO" tespiti için kullanılır

**Uyarı:** Reddit PRAW ile gerçek zamanlı sentiment analizi değil, periyodik snapshot alınır (her 30 dakikada bir).

---

### KAYNAK 6: FINRA ATS (Dark Pool)

**Tip:** Tamamen ücretsiz — kayıt gerekmez
**Kısıt:** T+1 gecikme (bugünkü dark pool verisi yarın sabah yayınlanır)
**Format:** CSV

```
URL: https://otctransparency.finra.org/otctransparency/AtsIssueData
     ?fileName=ATS_W_{YYYYMMDD}_{symbol}.csv
```

#### Çekilen Alanlar

| Alan | Açıklama | Sinyal |
|---|---|---|
| `totalWeeklyShareQuantity` | Haftalık toplam dark pool hacmi | `Dark_Pool_Volume` |
| `totalWeeklyTradeCount` | İşlem sayısı | Yön tahmini için |

**Önemli kısıt:**
FINRA verisi yön (alım/satım) içermez — sadece hacim verir. Dark pool yönü (bullish/bearish) doğrudan hesaplanamaz. Ancak:
- Dark pool hacmi artıyor + fiyat yavaşça yükseliyor → muhtemelen birikim
- Dark pool hacmi artıyor + fiyat düşüyor → muhtemelen dağıtım

Bu yaklaşım kesin değil, `Dark_Pool_Sentiment` sinyalinin `reliability` skoru düşük tutulur.

**Güncelleme ritmi:** Her sabah önceki günün verisi çekilir ve cache'lenir.

→ `Dark_Pool_Volume` sinyali: Günlük ortalamaya oran
→ `Dark_Pool_Sentiment` sinyali: Fiyat hareketiyle çapraz analiz (düşük güvenilirlik)

---

### KAYNAK 7: yfinance (Yahoo Finance — Yedek)

**Tip:** Gayri resmi Python kütüphanesi — ücretsiz
**Kullanım:** Finnhub'ın eksik bıraktığı fundamental verileri tamamlar
**Kısıt:** Yahoo'nun resmi API'ı değil. Yapısal değişime duyarlı.

```python
import yfinance as yf
ticker = yf.Ticker("NVDA")
info = ticker.info  # P/E, sektör ortalaması, vs.
```

**Ne zaman kullanılır:**
- Finnhub ücretsiz tier'ı `Forward_PE` veya `PE_vs_Sector_Avg` için yeterli veri döndürmediğinde
- Sektör ortalama P/E karşılaştırması için

**Birincil kaynak değil. Yedek olarak çalışır.**

---

## BÖLÜM 3: VERİ ÇEKME RİTMİ

```
SISTEM BAŞLANGICI (09:00 öncesi):
  ├── FRED → Tahvil yield, DXY (günlük veriler)
  ├── Finnhub → Earnings takvimi, ekonomik takvim, analist değişimleri
  ├── Finnhub → Tüm sembollerin fundamental verisi
  ├── FINRA → Önceki günün dark pool verisi
  └── SEC EDGAR → Son 48 saatin Form 4 dosyaları

HER DÖNGÜ (örn. 15 dakikada bir):
  ├── Alpaca Bars → 1m/5m/15m/1h/1D OHLCV (tüm semboller)
  ├── Alpaca News → Son haberleri çek, sentiment hesapla
  ├── Finnhub → Haber sentiment güncelle
  └── Finnhub → Yeni analist hareketi var mı?

SAATTE BİR:
  └── Reddit PRAW → WSB + stocks mention snapshot

GÜNLÜK (piyasa kapanışı sonrası):
  ├── SEC EDGAR → Form 4 günlük tarama
  ├── Finnhub → Earnings surprise güncelle
  └── FINRA → Dark pool verisi (ertesi gün sabaha hazır)

ÇEYREKLIK:
  └── SEC EDGAR → 13F dosyaları tarama
```

---

## BÖLÜM 4: KAPSANAMAYANn BOŞLUKLAR

### ❌ Options Verisi (IV, GEX, Put/Call, Max Pain)

**Etki:** Options cluster tamamen devre dışı. Şu sinyaller hesaplanamaz:
- `IV_Rank`, `IV_Percentile`, `HV_vs_IV_ratio`
- `Put_Call_Ratio`, `Options_Unusual_Activity`
- `Gamma_Exposure`, `Max_Pain`, `Options_Skew`

**Çözüm yolları (gelecekte):**
- Tradier API (~$10/ay) — options chain verisi, IV hesaplanabilir
- Unusual Whales (~$50/ay) — tam options flow + dark pool

**Geçici yaklaşım:**
Options cluster skoru `INSUFFICIENT_DATA` döner → LLM bu kümeyi değerlendirme dışı bırakır.

---

### ❌ Dark Pool Gerçek Zamanlı

**Etki:** `Dark_Pool_Sentiment` sinyali T+1 gecikmeli ve yön içermiyor.

**Geçici yaklaşım:**
- FINRA verisi hacim paterni için kullanılır
- Sinyalin `reliability_score` değeri düşük tutulur (0.35)
- Kurumsal birikim/dağıtım tespiti için Insider + 13F sinyalleriyle desteklenir

---

### ❌ Twitter/X Sentiment

**Karar:** Atlandı. API maliyeti ($100+/ay Basic tier) justifiye etmiyor.
Reddit WSB verisi benzer retail sentiment sinyali sağlıyor.

---

## BÖLÜM 5: KREDENSİYEL YÖNETİMİ

Tüm API anahtarları `.env` dosyasında tutulur. Repoya eklenmez.

```env
# Alpaca (mevcut)
ALPACA_API_KEY=...
ALPACA_SECRET_KEY=...

# Yeni eklenecekler
FRED_API_KEY=...
FINNHUB_API_KEY=...
REDDIT_CLIENT_ID=...
REDDIT_CLIENT_SECRET=...
REDDIT_USER_AGENT=TheWallStreet/1.0
```

SEC EDGAR ve FINRA için API key gerekmez. Yalnızca EDGAR için `User-Agent` header zorunludur.

---

## BÖLÜM 6: TASARIM KARARLARI (Kilitlendi)

| Karar | Seçilen Yol | Neden |
|---|---|---|
| Fiyat verisi | Alpaca (tek kaynak) | Zaten entegre, güvenilir |
| Makro yield | FRED API | Resmi Fed verisi, ücretsiz |
| Takvim + analist | Finnhub ücretsiz tier | Tüm ihtiyaçları karşılıyor |
| Haber | Alpaca + Finnhub | İki kaynak → daha geniş kapsam |
| Insider | SEC EDGAR | Resmi, ücretsiz, tam veri |
| Dark pool | FINRA (T+1) | Ücretsiz, kısıtlı ama kullanılabilir |
| Reddit | PRAW | Ücretsiz, yeterli retail signal |
| Twitter | Atlandı | Maliyet/değer oranı kötü |
| Options | Şimdilik yok | Gelecekte Tradier/Unusual Whales |
| Fundamental yedek | yfinance | Gayri resmi ama yaygın, çalışıyor |

---

*Bu belge yaşayan bir dokümandır.*
*Options kaynağı kararlaştırıldığında güncellenir.*
*Her yeni API entegrasyonunda bu belge önce güncellenir, sonra kod yazılır.*
