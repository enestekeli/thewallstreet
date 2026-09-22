# MASTER ARCHITECTURE
## The Wall Street — Sistemin Tam Tasarım Belgesi

> Bu belge, sistemin neden var olduğunu, nasıl düşündüğünü ve nasıl inşa edileceğini tanımlar.
> Kod yazmadan önce okunması zorunludur.

---

## BÖLÜM 1: OYUN TANIMI

### Ne İstiyoruz
- Ay sonunda tutarlı ve tekrarlanabilir kâr
- Sürekli piyasaya göre kendini güncelleyen bir sistem
- Neyin ne olduğunu gerçekten anlayan bir yapı

### Ne İstemiyoruz
- Tek seferlik büyük kazanç
- Kırılgan, rejim değişince çöken kurallar
- İnsan müdahalesi gerektiren kararlar

### Oyunun Gerçeği
```
Kazanmayı öğretemezsin.
Kaybetmemeyi öğretebilirsin.

Kaybetme yolları sonludur → Hepsi öğrenilebilir → Hepsinden kaçınılabilir.
Kaçınılanların geri kalanı = Tutarlı kâr.
```

---

## BÖLÜM 2: FELSEFİ ÇERÇEVE

### 2.1 Temel İlke — LLM Is Last, Evidence Is First

```
Yanlış yol:
"LLM ne derse onu yap"
→ Halüsinasyon riski, temelsiz karar

Doğru yol:
Veri topla → Sinyaller üret → Validate et → Sonra LLM sentezlesin
→ LLM kanıtları yorumlar, icat etmez
```

### 2.2 Piyasa Nedir

Piyasa bir sinyal işleme problemi değildir.
Piyasa, milyonlarca aktörün anlık kararlarının toplamıdır.
Bu kolektif zihin sürekli bir soruya cevap arar:

> *"Bu varlık ne kadar değerli?"*

Asla doğru cevabı bulamaz. Sürekli hata yapar, düzeltir, tekrar hata yapar.
**Bu hata döngüsü bizim oyun alanımızdır.**

### 2.3 Gerçek Rakiplerimiz

```
Renaissance / Citadel / Two Sigma:
→ Hız, veri miktarı, işlem hacmi avantajları
→ Bizim alanımız değil

Kurumsal Fonlar:
→ Büyük pozisyon açamazlar hızlıca
→ Kural bazlı, yavaş adaptasyon
→ Boşluklar var

Retail Yatırımcı:
→ Duygusal, momentum peşinde
→ Zirvelerde alır, diplerde satar
→ Bunun karşısında olmak uzun vadede kazandırır

Bizim Avantajımız:
→ Sabır (günler-haftalar tutabiliriz)
→ Esneklik (küçük pozisyon, hızlı adaptasyon)
→ Sentez kalitesi (tüm veriyi birleştiren sistem)
```

### 2.4 Piyasanın Gerçek Fiziği

**Reflexivity (Soros):**
Piyasalar gerçekliği yansıtmaz, gerçekliği yaratır.
Feedback loop her yönde çalışır. Sistem hangi loop'un aktif olduğunu bilmeli.

**Bilgi Hiyerarşisi:**
```
İçeridekiler → Kurumsal analistler → Bloomberg terminali
→ Twitter finans → Reddit → CNBC izleyicisi
```
Bilginin hangi katmanda olduğunu tespit etmek, ne olduğunu bilmekten daha değerlidir.

**Katılımcı Fiziği:**
Her fiyat hareketi bir "kim" taşır. Kim'i bilirsen ne olacağını tahmin edebilirsin.

**Narrative Gücü:**
Piyasalar matematik değil, hikaye üzerine çalışır.
Aktif narrative'in gücü ve yönü sürekli ölçülmelidir.

---

## BÖLÜM 3: SİSTEM MİMARİSİ

### Genel Akış

```
ALGILAMA → ANLAMA → STRATEJI → LLM → RİSK → EXECUTION → ÖĞRENME
```

### Katman 0: Algılama (Sensation)
**Ham veri. Yorum yok. Filtre yok.**

Her şey ham haliyle kaydedilir:
- Fiyat, hacim (tüm timeframe'ler)
- Haber akışı (gerçek zamanlı)
- Options flow
- Dark pool işlemleri
- Insider activity (SEC Form 4)
- Makro veriler (VIX, SPY, QQQ, DXY, tahvil)
- Sosyal medya (Reddit WSB, Twitter finans)
- Kurumsal pozisyonlar (13F, analist değişimleri)

**Kural:** Ham veri immutable'dır. Asla üzerine yazılmaz.

---

### Katman 1: Algı (Perception)
**Ham veri → Anlamlı sinyal**

Signal Registry burada çalışır.
Her sinyal bir plugin'dir.
Her plugin şunu üretir:

```json
{
  "name": "RSI_14_1m",
  "value": 73.4,
  "signal": "BEARISH",
  "strength": 0.82,
  "timeframe": "1m",
  "category": "momentum",
  "reliability_score": 0.71
}
```

**Sinyal kategorileri:**
- Trend (EMA, SuperTrend, Ichimoku, ADX...)
- Momentum (RSI, MACD, Stochastic, Williams %R, CCI...)
- Volatilite (Bollinger, ATR, Keltner, IV...)
- Hacim (OBV, VWAP, CMF, Volume Profile...)
- Kurumsal Akış (Dark Pool, Options Flow, Short Interest...)
- Sentiment (Haber, Sosyal Medya, Fear & Greed, VIX...)
- Makro (DXY, Tahvil Spread, Sektör Rotasyonu...)

**Mimari:** Plugin sistemi. Yeni sinyal = yeni Python dosyası. Sistem otomatik bulur ve yükler.

---

### Katman 2: Anlama (Understanding) ← KRİTİK KATMAN
**"Ne oluyor?" sorusunun cevabı**

Çoğu sistemin görmediği katman. Sinyallerin ötesinde, bağlamı anlamak.

#### Rejim Engine
```
Şu an hangi piyasa ortamındayız?

TRENDING_BULL  → Momentum çalışır, mean reversion çalışmaz
TRENDING_BEAR  → Short momentum çalışır
RANGING        → Mean reversion çalışır, momentum çalışmaz
HIGH_VOL_CHAOS → Çoğu strateji çalışmaz, bekle
RECOVERY       → Dikkatli alım fırsatları
```

#### Participant Engine
```
Bu hareketi kim yapıyor?

Institutional Accumulation → Dark pool + sessiz yükseliş
Retail FOMO               → Sosyal medya spike + hacim patlaması
Forced Liquidation        → Tek blok satış, sonra toparlanma
Index Rebalancing         → Ay/çeyrek sonu, birden fazla hisse
Market Maker Hedging      → Gamma exposure yüksek, opex yakın
```

#### Narrative Engine
```
Hangi hikaye aktif ve gücü ne?

Narrative Strength Score: 0-100
Narrative Direction: Güçleniyor / Stabil / Zayıflıyor
Competitor Narratives: Rakip hikaye var mı?
Pricing Status: Tam fiyatlandı mı, yoksa hâlâ hareket potansiyeli var mı?
```

#### Information Engine
```
Bilgi hangi katmanda?

Dark pool hareketi var, haber yok → Tier 2 (kurumsal bilgi)
Haber çıktı, fiyat tepkisi normal → Tier 3 (zamanında)
Reddit trend + sosyal medya → Tier 5 (geç)
CNBC breaking news → Tier 6 (çok geç)
```

---

### Katman 3: Strateji Portföyü
**Rejime göre doğru stratejiyi devreye al**

Her strateji bir ajan. Her ajan kendi rejimini bilir.
Rejim Engine "şu an trending" diyorsa momentum stratejisi ağırlık alır.

```
STRATEJI A: Momentum Rider
→ Aktif rejim: TRENDING_BULL / TRENDING_BEAR
→ Yakıt: Kurumsal akış + güçlü narrative + hacim

STRATEJI B: Mean Reversion Hunter
→ Aktif rejim: RANGING
→ Yakıt: Aşırı satım/alım + hacim düşüşü + destek/direnç

STRATEJI C: Breakout Catcher
→ Aktif rejim: RANGING → TRENDING geçişi
→ Yakıt: Sıkışma kırılımı + hacim patlaması + katalizör

STRATEJI D: News Shock Trader
→ Aktif rejim: Haber sonrası ilk 2 saat
→ Yakıt: Haber henüz tam fiyatlanmadı + sentiment güçlü

STRATEJI E: Institutional Follow
→ Aktif rejim: Dark pool sinyal var
→ Yakıt: Kurumsal birikim izleri + sessiz yükseliş

... yeni stratejiler eklenebilir ...
```

---

### Katman 4: LLM Synthesizer
**Tüm kanıtları alan hakim**

LLM icat etmez. LLM kanıtları yorumlar.

**Input:**
```json
{
  "symbol": "NVDA",
  "market_state": {
    "regime": "TRENDING_BULL",
    "participant": "Institutional Accumulation",
    "narrative": { "strength": 78, "direction": "Güçleniyor" },
    "information_tier": 2
  },
  "signals": [ ... tüm sinyal havuzu ... ],
  "active_strategies": [ ... hangisi aktif ve ne söylüyor ... ],
  "knowledge_context": "... Pinecone'dan çekilen tarihsel pattern ... ",
  "loss_rules": [ ... aktif kural listesi ... ],
  "portfolio_state": { "open_positions": 2, "cash_available": 84000 },
  "calendar_risks": [ "FOMC 3 gün sonra", "NVDA earnings 12 gün sonra" ]
}
```

**Output:**
```json
{
  "direction": "LONG",
  "conviction": 84,
  "entry_type": "Breakout confirmation",
  "key_evidence": [ "Dark pool birikim", "Narrative güçleniyor", "Institutional tier" ],
  "concerns": [ "FOMC 3 gün sonra — pozisyon küçük tut" ],
  "tp_percent": 2.1,
  "sl_percent": 1.2,
  "position_size_suggestion": "Normal × 0.7 (FOMC riski nedeniyle)"
}
```

**LLM Rolü:** 30 yıllık deneyimli Quant + Hedge Fund PM.
Elindeki kanıtları değerlendirir. Bulunmayan kanıtı icat etmez.
Belirsizlikte BEKLE der.

---

### Katman 5: Risk Governor
**Son kapı. Geçmeden önce her şeyi kontrol eder.**

Loss Taxonomy belgesindeki tüm kurallar burada uygulanır.

```
KESİN KURALLAR (asla geçilemez):
□ Günlük %2 kayıp aşıldı → Sistem durur
□ FOMC günü → Yeni giriş yok
□ Earnings 48 saat içinde → Yeni giriş yok
□ VIX > 35 → Yeni giriş yok
□ SPY günde %2 düşüş → Yeni giriş yok

GÜÇLÜ FİLTRELER:
□ ADX < 20 → Momentum stratejisi yok
□ Üst timeframe ters → Giriş yok
□ Portföy korelasyonu > 0.6 → Yeni giriş yok
□ Dark pool yok + sosyal pump → Giriş yok

AĞIRLIK AZALTMA:
□ VIX > 28 → Pozisyon ×0.5
□ Hacim düşük → Pozisyon ×0.5
□ Sinyal win rate %50 altı → Sinyal ağırlığı ×0.5
```

**Pozisyon Boyutu:**
```
Risk tutarı = Portföyün %1'i ($1,000)
Pozisyon büyüklüğü = Risk tutarı / (ATR × 1.3)
Maksimum tek pozisyon = $8,000
Maksimum açık pozisyon = 5
```

---

### Katman 6: Execution Agent
**Alpaca bracket order**

```
Market Buy + OCO (One Cancels Other):
  Take Profit: Limit order (yukarı)
  Stop Loss:   Stop order (aşağı)

Inverse ETF Mantığı (Cash Account):
  LONG sinyali → Normal hisseyi al (NVDA)
  SHORT sinyali → Inverse ETF'i al (NVDD)
  Asla açığa satış yok
```

---

### Katman 7: Learning Loop ← SİSTEMİN HAFIZASI

**Her kapanan trade → Sistem öğreniyor**

```
Trade kapandı (kâr veya zarar)
      ↓
Karar anının tam fotoğrafı kaydedildi
{tüm sinyaller + market state + LLM reasoning + sonuç}
      ↓
      ├── KÂRA KAPANDI:
      │   "Bu sinyal kombinasyonu bu rejimde çalıştı"
      │   Pinecone Alpha Evidence DB'ye yaz
      │   Sinyal ağırlığını hafifçe artır
      │
      └── ZARARA KAPANDI:
          Loss Classifier çalışır → Hangi kategori?
          Loss Pattern Detector → Daha önce gördük mü?
          │
          ├── İlk kez → Hafızaya kaydet, izle
          └── Tekrar → SİSTEMATİK KÖR NOKTA
                       Risk Governor'a kural ekle
                       Bir daha bu şartlarda giriş yok
```

**Pinecone Kullanımı — İki Ayrı Index:**

```
INDEX 1: Knowledge Base
→ İçerik: Trader kitapları, stratejiler, tarihsel patternler
→ Kullanım: LLM karar verirken "Bu setup'ta ustalar ne yapmış?"
→ Örnekler: Weinstein, Minervini, O'Neil, Livermore, PTJ

INDEX 2: Alpha Evidence DB
→ İçerik: Her validasyon sonucu, her trade outcome
→ Kullanım: "Bu sinyal kombinasyonu geçmişte nasıl sonuçlandı?"
→ Format: {sinyaller + rejim + sonuç + tarih}
→ Büyüme: Her trade'den sonra otomatik güncellenir
```

---

## BÖLÜM 4: VARLIK EVRENİ

### Top 10 Hisse + Inverse ETF Listesi

| Hisse | Sektör | Inverse ETF |
|-------|--------|-------------|
| NVDA | Yarı iletken / AI | NVDD |
| AMD | Çip | AMDD |
| AAPL | Tüketici elektroniği | AAPD |
| MSFT | Yazılım / Cloud / AI | MSFD |
| AMZN | E-ticaret / Cloud | AMZD |
| META | Sosyal medya / AI | METD |
| TSLA | Elektrikli araç | TSLQ |
| PLTR | Veri analitiği | PTLD |
| GOOGL | Arama / Cloud / AI | GGLS |
| COIN | Kripto proxy | CONX |

**Seçim Kriteri:** En yüksek likidite, kurumsal paranın döndüğü, AI/tech döneminin öncüleri.

### Makro Takip Listesi (Trade yok, bağlam için)
```
SPY, QQQ          → Genel piyasa yönü
VIX               → Korku seviyesi
DXY               → Dolar gücü
10Y Tahvil        → Faiz yönü
2Y-10Y Spread     → Resesyon göstergesi
XLK, XLF, XLE    → Sektör rotasyonu
```

---

## BÖLÜM 5: RİSK ÇERÇEVESİ ($100,000)

```
SERMAYE: $100,000

Tek işlem max risk:     $1,000  (sermayenin %1'i)
Tek pozisyon max:       $8,000  (sermayenin %8'i)
Aynı anda açık max:     5 pozisyon
Günlük zarar limiti:    $2,000  (%2) → Aşılırsa sistem o gün kapanır
Haftalık zarar limiti:  $5,000  (%5) → Aşılırsa hafta kapanır

Hedef:
  Ortalama: Ayda %3-5 ($3,000-$5,000)
  Kötü ay:  Maksimum -$2,000
  Risk/Reward: Minimum 1:1.5
```

**Pozisyon Boyutu Formülü:**
```
Pozisyon $ = Risk Tutarı / (ATR(14) × 1.3)
ATR yüksekse → Otomatik küçülür
ATR düşükse  → Normal büyüklük
```

---

## BÖLÜM 6: PAPER TRADING PROTOKOLÜ

### Paper Trading Nedir Bu Sistemde

Pratik yapmak için değil.
**Kayıp laboratuvarı** olarak kullanılır.

Amaç: Sistemin mümkün olduğu kadar farklı şekillerde kaybetmesini sağlamak.
Her kayıp = Ücretsiz ders. Her ders = Sisteme gömülen kural.

### Paper Trading Fazları

**Faz 1 — Kör Keşif (0-30 trade):**
```
Sistem kısıtlamasız çalışır
Kayıp kuralları minimal
Amaç: Ne tür kayıplar üretiyoruz?
Çıktı: İlk kayıp pattern haritası
```

**Faz 2 — Kural İnşası (31-100 trade):**
```
Faz 1'den çıkan kurallar Risk Governor'a ekleniyor
Her trade sonrası analiz
Amaç: Sistematik kör noktaları kapatmak
Çıktı: Olgunlaşmış Loss Taxonomy
```

**Faz 3 — Stabilizasyon (101-200 trade):**
```
Kurallar oturdu
Win rate ve consistency ölçülüyor
Amaç: Tutarlılık var mı?
Çıktı: Live'a geçiş kararı
```

### Live'a Geçiş Kriterleri
```
□ 200+ paper trade tamamlandı
□ Son 60 trade'de win rate > %55
□ Son 60 trade'de max drawdown < %8
□ 3 farklı piyasa rejiminde test edildi
□ Aylık bazda son 2 ay pozitif kapandı
□ Tüm Loss Taxonomy kategorileri en az 1 kez yaşandı ve kuralı oluşturuldu
```

---

## BÖLÜM 7: VERİ KAYNAKLARI

### Gerçek Zamanlı (WebSocket / API)
```
Alpaca WebSocket    → Fiyat, hacim, anlık quote
Alpaca News API     → Haber akışı (ücretsiz, yeterli başlangıç)
Reddit PRAW         → WSB ve finans subredditlerı
VIX Feed            → CBOE üzerinden
```

### Periyodik (Her döngüde çekilir)
```
Alpaca Bars API     → OHLCV (1m/5m/15m/1h/1D)
Options Flow        → Unusual Whales veya Market Chameleon
Dark Pool           → Finra Dark Pool verisi
Short Interest      → Finra veya IEX Cloud
Insider Activity    → SEC EDGAR Form 4
Ekonomik Takvim     → Investing.com API veya Finnhub
```

### Düşük Frekanslı (Günlük/Haftalık)
```
13F Dosyaları       → SEC EDGAR (çeyreklik, hedge fund pozisyonları)
Analist Değişimleri → Finnhub veya Benzinga
Earnings Takvimi    → Alpaca veya Earnings Whispers
```

---

## BÖLÜM 8: KAYIP TAKSONOMİSİ ÖZETI

Tam liste: `docs/loss_taxonomy.md`

**8 Ana Kategori:**
1. Rejim Hatası — Piyasanın fiziğini yanlış okumak
2. Zamanlama Hatası — Doğru fikir, yanlış an (earnings, FOMC, makro)
3. Katılımcı Hatası — Hareketi kimin yaptığını yanlış okumak
4. Narrative Hatası — Piyasanın hikayesini kaçırmak
5. Sinyal Çürümesi — Eskiden çalışanın artık çalışmaması
6. Portföy/Execution — Doğru karar, yanlış uygulama
7. Bilinmeyen Risk — Black swan, gray rhino
8. Sistem Hatası — Modelin kendi ürettiği yanlışlar

**Her kayıptan sonra:**
Sınıflandır → Pattern ara → Kural oluştur → Risk Governor'a ekle

---

## BÖLÜM 9: SİSTEMİN OLGUNLAŞMA HARİTASI

```
Ay 1-2:   Sistem kaybediyor
          Neden kaybettiğini bilmiyor
          Ama her kaybı kaydediyor

Ay 3-4:   Pattern'lar görünmeye başlıyor
          İlk kurallar oluşuyor
          Kayıp sayısı düşüyor

Ay 5-6:   Kör nokta haritası şekilleniyor
          Sistem "bu şartlarda bekle" diyor
          Tutarlılık başlıyor

Ay 7-12:  Ne zaman girmeyeceğini biliyor
          Geri kalan kurulumlar yüksek kaliteli
          Ay sonu tutarlı pozitif

Yıl 2+:   Yeni kör noktaları kendisi tespit ediyor
          Piyasa değişince adaptasyon hızlanıyor
          Knowledge Base büyüdükçe karar kalitesi artıyor
```

---

## BÖLÜM 10: HENÜZ KARAR VERİLMEYENLER

```
□ Teknoloji stack (Python kesin, database seçimi açık)
□ LLM seçimi (GPT-4o / Claude / ikisi paralel)
□ Signal Registry DSL derinliği (Python registry mi, gerçek DSL mi)
□ News kaynakları (Alpaca News yeterli mi, Finnhub eklenecek mi)
□ Options flow kaynağı (Unusual Whales API ücretsiz değil)
□ Replay Engine (geçmiş günleri simüle etme — eklenecek mi)
```

---

## BÖLÜM 11: BELGELER

```
docs/
├── master_architecture.md   ← Bu belge. Tek kaynak. Herşey buradan türer.
├── loss_taxonomy.md         ← Kayıp kategorileri ve kuralları (TAMAMLANDI)
├── signal_registry.md       ← Tüm sinyal listesi ve plugin yapısı (YAPILACAK)
├── llm_prompts.md           ← Her LLM çağrısının prompt şablonları (YAPILACAK)
├── data_sources.md          ← API listesi, frekanslar, maliyetler (YAPILACAK)
└── test_protocol.md         ← Paper trading kuralları ve geçiş kriterleri (YAPILACAK)
```

---

*Bu belge yaşayan bir belgedir.*
*Sistem geliştikçe, kararlar netleştikçe güncellenir.*
*Kod yazmadan önce bu belgedeki her bölüm üzerinde mutabakat sağlanmalıdır.*
