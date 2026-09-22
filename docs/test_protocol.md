# TEST PROTOKOLÜ
## The Wall Street — Paper Trading Kuralları ve Live Geçiş Kriterleri

> "Paper trading pratik yapmak için değil, kayıp laboratuvarı olarak kullanılır."
> Amaç: Sistemin mümkün olduğu kadar farklı şekillerde kaybetmesini sağlamak.
> Her kayıp = Ücretsiz ders. Her ders = Sisteme gömülen kural.

---

## BÖLÜM 1: TEST FELSEFESİ

### LLM Sistemlerinde Backtest Neden Tehlikelidir

Geleneksel algoritmik sistemlerde backtest standart bir araçtır.
LLM tabanlı sistemlerde **Lookahead Bias** (geleceği görme yanılgısı) nedeniyle tehlikelidir.

```
Problem:
LLM'in eğitim verisi 2024'e kadar olan tüm piyasa hareketlerini içeriyor.
2022 yılından bir kesit verip "Ne yaparsın?" dersen,
LLM o günkü fiyatı bilmese bile NVDA'nın o yıl ne yaptığını
"bilinçaltında" biliyor.

Sonuç:
Sahte başarı → Overfitting → Live'da çöküş
```

### Temel İlke

```
Karar Motoru (LLM dahil tüm sistem) → Sadece Forward Test
Base Signals (matematiksel formüller) → Sınırlı Replay izni var
Risk Governor (Python if/else kuralları) → Unit test yeterli
```

---

## BÖLÜM 2: TEST ORTAMLARI

### Ortam A — Alpaca Paper Account (Ana Test Ortamı)

**Ne için:** Karar Motorunun tamamı — LLM dahil
**Nasıl çalışır:** Alpaca'nın paper trading modunda gerçek piyasa fiyatlarıyla sanal işlem
**Avantaj:** Gerçek slippage, gerçek fill, bilinmeyen gelecek
**Kısıt:** Piyasa saatlerine bağlı, rejim çeşitliliği zaman ister

```python
# .env ayarı
ALPACA_BASE_URL=https://paper-api.alpaca.markets
ENABLE_LIVE_TRADING=false
```

Her paper trade gerçek bir trade gibi loglanır:
- Giriş anındaki tam sistem snapshot'ı (tüm sinyaller + LLM kararı)
- Çıkış sonucu (TP/SL/Manuel)
- Kâr/zarar miktarı ve yüzdesi

---

### Ortam B — Sınırlı Replay Engine (Yalnızca Base Signals)

**Ne için:** Matematiksel doğrulama — LLM dahil edilmez
**Soru:** "RSI divergence formülümüz doğru çalışıyor mu?"

**Kapsam:**
```
İzin verilenler:
✅ Katman A sinyallerinin formül doğruluğu (RSI, MACD, ATR hesabı)
✅ Chunking ve veri pipeline testi
✅ Risk Governor kural testi (aşağıya bak)

Yasak olanlar:
❌ LLM kararlarının geçmiş data üzerinde testi
❌ "Bu strateji 2022'de ne kadar kazanırdı?" sorusu
❌ Herhangi bir karar optimizasyonu
```

**Sembol maskeleme zorunludur:**
Replay sırasında LLM hiçbir şekilde devreye girmez.
Ama ileride hata yapılmaması için tarihsel veri üzerinde çalışırken
semboller de maskelenir:
```
NVDA → STOCK_A
MSFT → STOCK_B
Tarih → T+0, T-1, T-5 (gerçek tarih gösterilmez)
```

---

### Ortam C — Unit Test (Risk Governor ve HIGH_VOL_CHAOS)

**Ne için:** Risk Governor kurallarının çalıştığını doğrulamak

HIGH_VOL_CHAOS rejiminde sistemin yapması gereken tek şey
**hiç işlem yapmamaktır.** Bu LLM testi değil, kural testi.

```python
# Örnek unit test
def test_high_vol_chaos_blocks_entry():
    mock_state = MarketState(vix=38, regime="HIGH_VOL_CHAOS")
    result = risk_governor.check_entry(mock_state)
    assert result.allowed == False
    assert result.reason == "VIX > 35"

def test_fomc_day_blocks_entry():
    mock_calendar = CalendarState(hours_to_fomc=6)
    result = risk_governor.check_entry(mock_calendar)
    assert result.allowed == False

def test_daily_loss_limit_stops_system():
    mock_portfolio = PortfolioState(daily_pnl=-2100, capital=100000)
    result = risk_governor.check_entry(mock_portfolio)
    assert result.allowed == False
    assert result.system_halt == True
```

HIGH_VOL_CHAOS için paper trading'de bu rejimi beklemeye gerek yok.
Unit test geçtiyse → bu rejim için sistem hazır sayılır.

---

## BÖLÜM 3: PAPER TRADING FAZLARI

### Faz 1 — Kör Keşif (Trade 1–30)

```
Amaç: Ne tür kayıplar üretiyoruz?
Kural: Sistem kısıtlamasız çalışır. Loss Taxonomy kuralları minimaldedir.
Beklenti: Sistem çok kaybedecek. Bu istenen şeydir.
```

**Bu fazda yapılanlar:**
- Her trade loglanır, dokunulmaz
- İnsan müdahalesi sadece sistem çökmelerinde
- Faz sonunda kayıp pattern haritası çıkarılır:
  - Hangi Loss Taxonomy kategorisinden en çok kayıp geldi?
  - Hangi piyasa koşullarında kayıplar yoğunlaşıyor?
  - Hangi sinyal kombinasyonları tutarlı olarak yanıltıcı?

**Faz 1 çıktısı:** İlk Loss Pattern Haritası → Faz 2'nin başlangıç kuralları

---

### Faz 2 — Kural İnşası (Trade 31–100)

```
Amaç: Sistematik kör noktaları kapatmak
Kural: Faz 1'den çıkan kurallar Risk Governor'a ekleniyor
       Her kapanan zarar → LLM analiz eder → İnsan onaylar → Kural eklenir
```

**Human-in-the-Loop Öğrenme Akışı:**

```
Trade zarara kapandı
       ↓
Loss Classification Prompt (LLM) çalışır
       ↓
LLM öneri üretir:
{
  "primary_category": "TIMING_ERROR",
  "root_cause": "...",
  "rule_recommendation": {
    "rule": "FOMC 48 saat öncesi + VIX yükseliş trendinde giriş yok",
    "confidence": 0.79,
    "add_to_risk_governor": true
  }
}
       ↓
Telegram bildirimi düşer:
"⚠️ Zarar Analizi — NVDA SHORT
 Kategori: TIMING_ERROR (Kategori 2.1)
 Kök neden: FOMC 36 saat öncesi giriş yapıldı
 Önerilen kural: [kural metni]
 Risk Governor'a eklensin mi? [Y/N]"
       ↓
Sen onaylarsan → Risk Governor'a eklenir + Alpha Evidence DB'ye yazılır
Sen reddedersen → Sadece log'a düşer, izleme listesine alınır
```

**Önemli kural:**
LLM'in önerdiği kural hiçbir zaman otomatik olarak sisteme gömülmez.
Her kural insan onayı gerektirir. Bu Faz 3 sonrasında da değişmez.

**Faz 2 çıktısı:** Olgunlaşmış Loss Taxonomy, test edilmiş kural seti

---

### Faz 3 — Stabilizasyon (Trade 101–200)

```
Amaç: Tutarlılık var mı?
Kural: Kurallar büyük ölçüde oturdu. Küçük düzenlemeler yapılıyor.
Ölçüm: Tüm metrikler aktif takipte.
```

**Bu fazda yapılanlar:**
- Her 20 trade'de bir metrik raporu üretilir
- Rejim bazlı performans ayrı ayrı takip edilir
- Kural önerileri hâlâ insan onayına düşer
- Win rate ve consistency eğrisi izlenir

**Faz 3 çıktısı:** Live geçiş kararı için veri tabanı

---

## BÖLÜM 4: METRİKLER VE EŞİKLER

### Birincil Metrikler (Live Geçiş İçin Zorunlu)

| Metrik | Formül | Minimum Eşik | Neden |
|---|---|---|---|
| **Win Rate** | Kârlı trade / Toplam trade | > %55 | Temel sağlık göstergesi |
| **Profit Factor** | Brüt kâr / Brüt zarar | > 1.5 | Sistemin net pozitif ürettiğini kanıtlar |
| **Avg Win / Avg Loss** | Ortalama kâr / Ortalama zarar | > 1.5 | Kategori 6.4 hatasına düşülmediğini kanıtlar |
| **Max Drawdown** | En büyük tepe-dip düşüşü | < %8 | Sermaye koruma |

### İkincil Metrikler (Yön Gösterici)

| Metrik | Açıklama | Hedef |
|---|---|---|
| **Consecutive Losses** | Arka arkaya max zarar sayısı | ≤ 5 |
| **Recovery Factor** | Net kâr / Max drawdown | > 2.0 |
| **Trade Frequency** | Günde ortalama sinyal sayısı | 0.5–3 arası |

Çok az sinyal → Sistem fazla bekliyor, fırsat kaçırıyor
Çok fazla sinyal → Sistem kalite filtrelemesi yapmıyor

### Rejim Bazlı Win Rate (En Kritik)

Genel win rate yanıltıcı olabilir. Her rejim ayrı ayrı değerlendirilir.

| Rejim | Minimum Win Rate | Trade Sayısı |
|---|---|---|
| TRENDING_BULL | %55 | ≥ 20 trade |
| TRENDING_BEAR | %55 | ≥ 20 trade |
| RANGING | %50 | ≥ 20 trade |
| RECOVERY | %50 | ≥ 10 trade |
| HIGH_VOL_CHAOS | Unit test yeterli | — |

**Kural:** Herhangi bir rejimde win rate eşiğin altındaysa live geçiş yapılamaz.
Genel win rate %65 olsa bile.

---

## BÖLÜM 5: REJİM COVERAGE PROTOKOLLERİ

### Senaryo A — Normal Durum

Canlı paper ortamında tüm rejimler doğal olarak görüldü.
Her rejimde minimum 20 trade tamamlandı.
→ Standart metrik kontrolü yapılır.

### Senaryo B — Eksik Rejim (2 Ay Sonunda)

2 ay paper trading sonunda bazı rejimler görülmedi.
Örnek: Piyasa boyunca TRENDING_BULL'da kaldı, RANGING görülmedi.

```
Eksik rejim tespiti:
  Trade sayısı < 20 olan rejimler listelenir

Çözüm:
  Sınırlı Replay Engine devreye girer
  Kısıt: LLM dahil edilmez
  Sadece şu sorular yanıtlanır:
    - Risk Governor bu rejimde doğru kural uyguladı mı?
    - Sinyal hesaplamaları bu rejimde bozuluyor mu?
    - Pozisyon büyüklüğü ATR'ye göre doğru hesaplandı mı?
```

### Senaryo C — HIGH_VOL_CHAOS

Canlı piyasada VIX > 35 nadiren görülür.
Bu rejim için paper trading beklenmez.

```
Gerekli testler (Ortam C — Unit Test):
□ VIX > 35 → Sistem yeni giriş reddetti mi?
□ SPY %2+ düşüş → Açık pozisyonlar yarıya indi mi?
□ Günlük %2 zarar limiti → Sistem o gün kapandı mı?

Tüm unit testler geçti → HIGH_VOL_CHAOS coverage tamamlandı.
```

---

## BÖLÜM 6: LOSS TAXONOMY COVERAGE

Live geçiş için 8 kayıp kategorisinin her biri en az 1 kez yaşanmış
ve kural oluşturulmuş olmalıdır.

| Kategori | Durum | Oluşturulan Kural |
|---|---|---|
| 1. Rejim Hatası | ⬜ Bekleniyor | — |
| 2. Zamanlama Hatası | ⬜ Bekleniyor | — |
| 3. Katılımcı Hatası | ⬜ Bekleniyor | — |
| 4. Narrative Hatası | ⬜ Bekleniyor | — |
| 5. Sinyal Çürümesi | ⬜ Bekleniyor | — |
| 6. Portföy/Execution | ⬜ Bekleniyor | — |
| 7. Bilinmeyen Risk | ⬜ Bekleniyor | — |
| 8. Sistem Hatası | ⬜ Bekleniyor | — |

Bu tablo paper trading sürecinde güncellenir.
Faz 3 sonunda tüm satırlar ✅ olmalıdır.

**Önemli not:**
Bazı kategoriler doğal olarak görülmeyebilir (örn. Kategori 7 — Black Swan).
Bu durumda: Tarihsel bir olayın (COVID düşüşü, 2022 Fed şoku gibi) Risk Governor
üzerindeki etkisi Ortam B'de simüle edilir. LLM testi yapılmaz.

---

## BÖLÜM 7: LİVE GEÇİŞ KRİTERLERİ

Aşağıdaki tüm kutular işaretlenmeden live geçiş yapılamaz.

### Zorunlu Kriterler

```
TRADE HACMİ:
□ 200+ paper trade tamamlandı

METRİK EŞİKLERİ (Son 60 trade):
□ Genel win rate > %55
□ Profit Factor > 1.5
□ Avg Win / Avg Loss > 1.5
□ Max drawdown < %8

REJİM COVERAGE:
□ TRENDING_BULL: ≥ 20 trade, win rate > %55
□ TRENDING_BEAR: ≥ 20 trade, win rate > %55
□ RANGING: ≥ 20 trade, win rate > %50
□ RECOVERY: ≥ 10 trade, win rate > %50
□ HIGH_VOL_CHAOS: Unit testler geçildi

ÖĞRENME DÖNGÜSÜ:
□ Loss Taxonomy 8 kategorinin tamamı en az 1 kez yaşandı
□ Her kategoride en az 1 kural oluşturuldu ve Risk Governor'a eklendi
□ LLM'in zarar sınıflandırma isabeti: Son 20 zarar için %60+

TUTARLILIK:
□ Son 2 ay aylık bazda pozitif kapandı
□ 5'ten fazla arka arkaya zarar olmadı (son 60 trade)

SİSTEM SAĞLIĞI:
□ Tüm API entegrasyonları stabil (son 30 gün)
□ Veri kalitesi hataları < %1 (stale data, missing data)
□ Ortalama döngü süresi < 60 saniye
```

### Live Geçiş Aşamaları

Live'a geçiş tek seferlik bir karar değil, kademeli bir süreçtir.

```
AŞAMA 1 — Mikro Live ($1,000 sermaye)
  Tam sistem canlı, ama sermaye küçük
  2 hafta: Hiçbir şey kırılıyor mu?
  Metrikler paper ile uyuşuyor mu?

AŞAMA 2 — Küçük Live ($10,000 sermaye)
  1 ay: Slippage, execution kalitesi kontrol
  Tüm metrikler paper ile uyumlu mu?

AŞAMA 3 — Tam Live ($100,000 sermaye)
  Tüm sistemler tam kapasitede
```

Her aşama arasında 2 haftalık "soğuma" süresi zorunludur.
Bir aşamada metrikler hedefin altına düşerse bir önceki aşamaya geri dönülür.

---

## BÖLÜM 8: GÜNLÜK İZLEME PROTOKOLÜ

### Her Trade Sonrası (Otomatik)

```
Trade kapandı
    ↓
Trade snapshot'ı kaydedildi:
{
  entry_time, exit_time, symbol, direction,
  entry_price, exit_price, pnl, pnl_pct,
  exit_reason,           # TP / SL / Manual
  regime_at_entry,
  all_signals_at_entry,
  llm_output_at_entry,
  market_state_at_entry
}
    ↓
Zarar mı? → Loss Classification Prompt çalışır → Telegram'a düşer
Kâr mı?  → Alpha Evidence DB'ye sinyal kombinasyonu yazılır
```

### Her 20 Trade'de Bir (Manuel İnceleme)

```
□ Metrik tablosu güncellendi mi?
□ Rejim bazlı win rate tablosu güncellendi mi?
□ Yeni eklenen kurallar beklenen etkiyi yaptı mı?
□ Herhangi bir sinyal "decaying" statüsüne geçti mi?
□ Trade frequency hedef aralıkta mı (0.5–3/gün)?
```

### Aylık Değerlendirme

```
□ Hangi Loss Taxonomy kategorisinden en çok kayıp geldi?
□ Hangi sinyaller bu ay "dead" statüsüne geçti?
□ LLM conviction skorları ile win rate korelasyonu nerede?
  (Conviction > 80 → win rate ne? Hedef > %60)
□ Yeni kural önerileri isabetli miydi?
□ Bir sonraki faza geçiş kriterleri karşılandı mı?
```

---

## BÖLÜM 9: TASARIM KARARLARI (Kilitlendi)

| Karar | Seçilen Yol | Neden |
|---|---|---|
| Test ortamı | Alpaca Paper (Forward) | LLM lookahead bias riski |
| Backtest | Sadece Base Signals, LLM'siz | Lookahead bias önleme |
| Sembol maskeleme | Replay'de zorunlu | Ekstra koruma katmanı |
| HIGH_VOL_CHAOS testi | Unit test yeterli | Bu rejimde sistem zaten durur |
| Öğrenme otomasyonu | Yarı otomatik (insan onayı) | LLM halüsinasyonu Risk Governor'a girmesin |
| Tam otomatik kural ekleme | Hiçbir zaman | Kritik kararlar insan kontrolünde kalır |
| Ana metrikler | Win Rate + Profit Factor + Avg Win/Loss + Rejim bazlı | Basit, net, anlamlı |
| Sharpe Ratio | Dahil edilmedi | 200 trade ile istatistiksel olarak güvenilmez |
| Live geçiş | Kademeli (3 aşama) | Ani geçişin riskleri yüksek |

---

*Bu belge yaşayan bir dokümandır.*
*Her faz tamamlandığında Loss Taxonomy Coverage tablosu güncellenir.*
*Live geçiş kriterleri aşılamaz — kısayol yoktur.*
