# KAYIP TAKSONOMİSİ
## The Wall Street — Sistemin Öğrenme Temeli

> "Kazanmayı öğretemezsin. Kaybetmemeyi öğretebilirsin."
> Kaybetmemenin yolları sonludur. Bu belge o yolların tam haritasıdır.

---

## Nasıl Kullanılır

Her kapanan zarar için sistem şu soruları sorar:
1. Bu kayıp hangi kategoriye giriyor?
2. Giriş anında uyarı işareti var mıydı?
3. Bu daha önce oldu mu? (Pattern mi?)
4. Kural olarak sisteme nasıl gömülür?

Cevaplar `Alpha Evidence DB`'ye yazılır. Tekrar eden pattern → Risk Governor'a kural olarak eklenir.

---

## KATEGORİ 1: REJİM HATASI
> Piyasanın "fiziğini" yanlış okumak

### 1.1 Trend / Range Yanılgısı
**Ne olur:** Sistem trend var sandı, piyasa aslında yatay hareket ediyordu. Momentum sinyalleri çalışmadı.
**Tespit:** Kırılımdan sonra fiyat geri döndü. ATR daralıyor. Bollinger bantları sıkışıyor.
**Uyarı işaretleri:**
- ADX < 20 (trend gücü zayıf)
- Bollinger bant genişliği son 20 günün en darı
- Son 3 kırılımın 2'si başarısız olmuş
**Kural:** ADX < 20 iken momentum stratejisi devre dışı.

---

### 1.2 Volatilite Rejimi Yanılgısı
**Ne olur:** Sistem sakin piyasa varsaydı. Ani vol patlaması stop'u geçti.
**Tespit:** VIX aniden yükseldi. ATR ortalamayı aştı. Mum gövdeleri büyüdü.
**Uyarı işaretleri:**
- VIX son 5 günün ortalamasının %20 üstünde
- ATR son 10 günün ortalamasının 1.5 katı
- Önceki seansta olağandışı hacim spike
**Kural:** VIX > 28 iken pozisyon büyüklüğü yarıya düşer. VIX > 35 iken yeni giriş yok.

---

### 1.3 Likidite Rejimi Yanılgısı
**Ne olur:** Bid/ask spreadi genişledi. Planlanan fiyattan giriş/çıkış yapılamadı. Slippage kaybı.
**Tespit:** Spread normalin 2 katı. Seansın ilk/son 30 dakikası. Hacim düşük.
**Uyarı işaretleri:**
- Günlük hacim 30 günlük ortalamanın %50 altında
- Seans açılış/kapanışa 30 dk kaldı
- Opex haftasında gün ortası
**Kural:** Ortalama hacmin %50 altındaki günlerde pozisyon büyüklüğü %50 azaltılır.

---

### 1.4 Korelasyon Rejimi Çöküşü
**Ne olur:** Birlikte hareket eden varlıklar ayrıştı. Hedge beklenen korumayı sağlamadı.
**Tespit:** NVDA ile QQQ korelasyonu son 10 günde 0.8'den 0.3'e düştü.
**Uyarı işaretleri:**
- 20 günlük rolling korelasyon tarihi ortalamanın %40 altında
- Sektör rotasyonu başladı (XLK zayıflarken XLF güçleniyor)
- Hisse spesifik haber var, genel piyasadan ayrışıyor
**Kural:** Korelasyon bozulduğunda pair/hedge stratejileri durdurulur.

---

## KATEGORİ 2: ZAMANLAMA HATASI
> Doğru fikir, yanlış an

### 2.1 Takvim Riski — Earnings
**Ne olur:** Pozisyon açık iken earnings açıklandı. Beklentinin altında → %8 düşüş.
**Tespit:** Earnings tarihi biliniyordu ama sisteme entegre edilmemişti.
**Uyarı işaretleri:**
- Earnings 72 saat içinde
- IV (implied volatility) son 2 haftada belirgin şekilde yükseliyor
- Options market büyük hareket fiyatlıyor
**Kural:**
- Earnings 48 saat öncesinde yeni giriş yok
- Açık pozisyon varsa: Ya kapat ya hedge et ya da küçült

---

### 2.2 Takvim Riski — Fed / Merkez Bankası
**Ne olur:** FOMC toplantısı veya açıklama günü. Piyasa dondu ya da aşırı tepki verdi.
**Tespit:** Fed takvimi kontrol edilmemişti.
**Uyarı işaretleri:**
- FOMC toplantısı 24 saat içinde
- Fed üyesi konuşması gündemde
- Piyasa son 3 günde dar bantta bekliyor (beklenti modunu gösterir)
**Kural:** FOMC günü ve öncesinde yeni giriş yok. Açık pozisyon küçültülür.

---

### 2.3 Takvim Riski — Makro Veri
**Ne olur:** CPI, NFP, GDP açıklaması. Beklentiden sapma büyük hareket yarattı.
**Tespit:** Ekonomik takvim takip edilmiyordu.
**Uyarı işaretleri:**
- Majör makro veri 24 saat içinde (CPI, NFP, GDP, PCE, ISM)
- Önceki açıklamada büyük sürpriz yaşandı (piyasa hassas)
**Kural:** Majör makro veri gününde ve öncesinde yeni giriş yok.

---

### 2.4 Takvim Riski — Jeopolitik / Anlık Olay
**Ne olur:** Trump tweeti, savaş haberi, yaptırım açıklaması. Öngörülemez ama pattern var.
**Tespit:** Geriye dönük: haber çıktı, piyasa tepki verdi.
**Uyarı işaretleri:**
- Jeopolitik gerilim haberleri artıyor (news sentiment monitor)
- VIX yükseliş trendinde
- Önceki 48 saatte olağandışı kurumsal satış
**Kural:** Jeopolitik risk skoru yüksekken pozisyon büyüklüğü azaltılır.

---

### 2.5 Çok Erken Giriş — "Doğru Fikir, Yanlış Zaman"
**Ne olur:** Tez doğruydu. Ama piyasa 3 hafta sonra anladı. O arada stop kesildi.
**Tespit:** Trade kapandıktan sonra beklenen hareket gerçekleşti.
**Uyarı işaretleri:**
- Kataliz yok (haberi, akışı, tetikleyicisi olmayan teknik kurulum)
- Kurumsal akış henüz başlamamış
- Narrative henüz mainstream değil
**Kural:** Katalizör olmadan giriş yok. "Doğru görünüyor" yeterli değil.

---

### 2.6 Çok Geç Giriş — "Haber Zaten Fiyatlandı"
**Ne olur:** Haberden sonra FOMO ile girildi. Piyasa "buy the rumor, sell the news" yaptı.
**Tespit:** Haberin ardından ilk %3 hareketten sonra girildi, geri döndü.
**Uyarı işaretleri:**
- Haber 4+ saat önce çıktı
- Fiyat zaten %2+ hareket etti
- Hacim haberin hemen ardından zirve yapıp düşüyor (tükenme)
- Reddit/Twitter'da artık herkes konuşuyor
**Kural:** Haberin çıkmasından 2 saat sonra momentum girişi yok. Sadece konsolidasyon kırılımı beklenir.

---

## KATEGORİ 3: KATILIMCI HATASI
> Hareketi kimin yaptığını yanlış okumak

### 3.1 Retail Pump'ı Kurumsal Birikim Sanmak
**Ne olur:** Fiyat yükseldi, hacim arttı. "Kurumsal alım" sanıldı. Aslında Reddit/sosyal medya pumpu. Sonra dump geldi.
**Tespit:** Dark pool işlem yok. Options flow yok. Sadece spot hacim var. Sosyal medya'da trending.
**Uyarı işaretleri:**
- Dark pool volume yok veya çok düşük
- Options unusual activity yok
- Reddit/WSB'de mention sayısı son 24 saatte 10x arttı
- Shorting interest ani düşüş (short squeeze sinyali — dikkatli ol)
**Kural:** Dark pool veya options konfirmasyonu olmadan sosyal medya driven harekete giriş yok.

---

### 3.2 Zorunlu Likidasyonu Dağıtım Sanmak
**Ne olur:** Büyük satış gördü, "kurumsal dağıtım başlıyor" sandı. Aslında bir fonun zorunlu likidasyon yapmasıydı. Tek seferlik.
**Tespit:** Tek blok büyük satış. Sonrasında fiyat toparladı.
**Uyarı işaretleri:**
- Tek bir devasa blok satış, sonra normal işlem
- Haber yok, fundamental değişim yok
- Kısa sürede fiyat toparlanıyor
**Kural:** Tek blok satış sonrası hemen short'a girme. Devamı gelip gelmediğini bekle.

---

### 3.3 Index / ETF Rebalancing Hareketini Organik Sanmak
**Ne olur:** S&P 500 rebalancing veya büyük ETF'in dönemsel alımı/satımı. Geçici hareket. Ama kalıcı sanıldı.
**Tespit:** Ay/çeyrek sonu. Spesifik hisse için özel bir neden yok.
**Uyarı işaretleri:**
- Ayın son haftası veya çeyrek sonu
- Birden fazla hisse aynı anda benzer hareket yapıyor
- İlgili sektörde eş zamanlı hareket
**Kural:** Çeyrek sonu rebalancing dönemlerinde trend sinyallerine daha düşük güven.

---

### 3.4 Market Maker Hedge'ini Yön Sinyali Sanmak
**Ne olur:** Büyük options pozisyon açıldı. Market maker bunu hedge ederken fiyatı hareket ettirdi. Yön sinyali sanıldı.
**Tespit:** Gamma exposure yüksek. Dealer hedging mekaniği aktif.
**Uyarı işaretleri:**
- Büyük opsiyon pozisyonu var (GEX — Gamma Exposure yüksek)
- Strike yakınında fiyat "mıknatıslanıyor"
- Opex haftası
**Kural:** Opex haftasında fiyat hareketlerini standart sinyaller ile değerlendirme. GEX haritasına bak.

---

## KATEGORİ 4: NARRATİVE HATASI
> Piyasanın "hikayesini" yanlış okumak

### 4.1 Dominant Narrative'e Karşı İşlem
**Ne olur:** Teknik sinyaller AL dedi. Ama piyasanın genel hikayesi o hisse için negatifti. Narrative tekniği yendi.
**Tespit:** Trade kaybetti. Geriye bakınca sector veya macro narrative ters yöndeydi.
**Uyarı işaretleri:**
- Sektör ETF'i son 2 haftada %5+ düşüşte
- AI/GPT sentiment o hisse için sistematik negatif
- Analist downgrade sayısı artıyor
- Kurumsal büyükler sektörden çıkıyor (13F değişimi)
**Kural:** Sektör narrative negatifken tek hisse long sinyalinin güven skoru %30 düşürülür.

---

### 4.2 Narrative Çöküşü — Trade Açıkken
**Ne olur:** Girişte narrative pozitifti. Trade açıkken narrative değişti. (Örnek: "AI büyümesi yavaşlıyor" haberi NVDA'yı vurdu)
**Tespit:** Narrative sentiment ani negatif dönüş. Fiyat gapli düştü.
**Uyarı işaretleri:** (önceden görülmesi zor ama izlenebilir)
- Narrative zirve yapmış olabilir (artık "herkes biliyor")
- Rakip narrative güçleniyor
- Sektör liderlerinde zayıflama başladı
**Kural:** Pozisyon açıkken günlük narrative health check. Zayıflama görülünce pozisyon küçültülür.

---

### 4.3 Narrative Zaten Tam Fiyatlandı
**Ne olur:** "Harika şirket, alacağız" denildi. Ama piyasa bunu 1 yıl önce fiyatlamıştı. P/E 80x. Hareket kalmadı.
**Tespit:** Giriş sonrası flat veya yavaş düşüş. Fundamental değişim yok ama hareket yok.
**Uyarı işaretleri:**
- Hisse son 1 yılda %100+ getiri yaptı
- P/E sektör ortalamasının 2x üzerinde
- Analist hedef fiyatları mevcut fiyata yakın
**Kural:** Zaten "herkesin bildiği" hikayelerde momentum girişi için ekstra katalizör şart.

---

## KATEGORİ 5: SİNYAL ÇÜRÜMESI
> Daha önce çalışan şeyin artık çalışmaması

### 5.1 Kalabalık Trade — Alpha Erozyonu
**Ne olur:** RSI oversold stratejisi mükemmel çalışıyordu. Çok fazla kişi kullandı. Artık çalışmıyor.
**Tespit:** Son 30 trade'de bu sinyalin win rate'i düşüyor.
**Uyarı işaretleri:**
- Sinyal win rate'i son 20 trade'de %60'tan %45'e düştü
- Sinyalin ortalama getirisi azalıyor
- Sinyal zamanlaması kötüleşiyor (eskiden 2 bar içinde çalışırdı, şimdi 8 bar)
**Kural:** 20 trade'lik rolling window'da win rate %50 altına düşünce sinyal ağırlığı otomatik azaltılır. %45 altında devre dışı.

---

### 5.2 Piyasa Yapısı Değişimi
**Ne olur:** 2022 öncesinde çalışan strateji 2022 sonrası çalışmıyor. Faiz rejimi değişti.
**Tespit:** Strateji performansı belirli bir tarihten sonra sistematik kötüleşti.
**Uyarı işaretleri:**
- Fed politikası değişti
- VIX yeni ortalama seviyeye yerleşti
- Algoritmaların genel davranışı değişti (correlation matrix farklılaştı)
**Kural:** Her çeyrekte tüm sinyallerin "dönem analizi" yapılır. Belirli tarihten sonra performans değiştiyse yeniden kalibrasyon.

---

### 5.3 Tek Zaman Dilimine Körleşme
**Ne olur:** 5 dakikalık grafik AL dedi. Ama günlük grafik kuvvetli düşüş trendindeydi. Küçük timeframe büyük trendi görmedi.
**Tespit:** Doğru timeframe'de yanlış yönde işlem.
**Uyarı işaretleri:**
- 1D trend ile 5m sinyali çelişiyor
- Üst timeframe'de majör direnç var
- Üst timeframe'de son 5 günde benzer setup reddedildi
**Kural:** Tüm sinyaller için üst timeframe alignment kontrolü zorunlu. Üst timeframe ters ise alt timeframe sinyali geçersiz sayılır.

---

## KATEGORİ 6: PORTFÖY / EXECUTION HATASI
> Doğru karar, yanlış uygulama

### 6.1 Pozisyon Büyüklüğü Hatası
**Ne olur:** Stop geldi ama kayıp tolere edilebilir limitin üstündeydi. Pozisyon çok büyüktü.
**Tespit:** Tek trade'de portföyün %5'inden fazlası kaybedildi.
**Uyarı işaretleri:**
- ATR yüksek iken standart pozisyon büyüklüğü kullanıldı
- Volatilite hesaba katılmadı
**Kural:** Pozisyon büyüklüğü = Risk tutarı / (ATR × katsayı). ATR yüksekse otomatik küçülür.

---

### 6.2 Stop Çok Dar — Gürültüde Kesilme
**Ne olur:** Stop mantıklı bir teknik seviyede değil, keyfi yüzdede koyuldu. Normal piyasa gürültüsü kesti.
**Tespit:** Stop kesildi, sonra fiyat beklenen yöne devam etti.
**Uyarı işaretleri:**
- Stop, ATR'nin altında bir mesafede
- Majör destek/direnç seviyesi gözetilmedi
**Kural:** Stop her zaman ATR bazlı. Minimum mesafe = 1.5 × ATR(14).

---

### 6.3 Korelasyonlu Portföy — Gerçek Çeşitlendirme Yok
**Ne olur:** 5 pozisyon açık. Piyasa düştüğünde hepsi aynı anda düştü. Çünkü hepsi NASDAQ/Tech'e yüksek korelasyonlu.
**Tespit:** Tüm pozisyonlar aynı anda stop'a geldi.
**Uyarı işaretleri:**
- Açık pozisyonların birbirleriyle korelasyonu > 0.7
- Aynı sektörde birden fazla pozisyon
- Hepsi aynı macro faktöre (faiz, dolar) duyarlı
**Kural:** Portföy korelasyon matrisi her giriş öncesi kontrol edilir. Ortalama portföy korelasyonu > 0.6 ise yeni giriş yok.

---

### 6.4 Kazananı Erken Kesme / Kaybedeni Uzun Tutma
**Ne olur:** İnsan psikolojisinin en klasik hatası. Ama sistem de bunu yapabilir (eğer kurallar yanlışsa).
**Tespit:** Kapanan TP'ler küçük. Kapanan SL'ler büyük. Risk/reward negatife döndü.
**Uyarı işaretleri:**
- Son 20 trade'de average win < average loss
- TP hedefleri tutarlı olarak düşük koyuluyor
**Kural:** Minimum Risk/Reward = 1:1.5. TP hedefi ATR × 2, SL ATR × 1.3 baz alınır.

---

## KATEGORİ 7: BİLİNMEYEN RİSK
> Modellenemeyen olaylar

### 7.1 Black Swan — Öngörülemez
**Tanım:** COVID, 9/11, büyük banka iflası. Hiçbir model tahmin edemez.
**Yapılabilecek tek şey:**
- Pozisyon büyüklükleri her zaman küçük tut
- Maksimum drawdown limiti aşılınca sistem durur
- Hiçbir zaman tüm sermayeyi riske atma
**Kural:** Günlük max zarar = Portföyün %2'si. Haftalık = %5. Bu limit aşılırsa sistem o hafta kapanır.

---

### 7.2 Gray Rhino — Görülen Ama Görmezden Gelinen Risk
**Tanım:** "Fed çok uzun süre düşük faiz tuttu, bu bozulacak" — herkes biliyordu ama 2022'ye kadar kimse ciddiye almadı.
**Tespit:** Makro birikim riski artıyor ama piyasa fiyatlamıyor.
**Uyarı işaretleri:**
- Yield curve uzun süredir inverted
- Kredi spreadleri yavaş yavaş genişliyor
- Kurumsal insider satışları son çeyrekte artıyor
- Değerlemeler tarihi zirvelerde
**Kural:** Gray rhino skoru yüksekken tüm pozisyon büyüklükleri %50 azaltılır. Sistem "defensive mode"a girer.

---

### 7.3 Bulaşma Riski
**Ne olur:** İlgisiz bir sektörde kriz çıktı. Panik tüm piyasaya yayıldı. (Örnek: 2023 SVB iflası → tüm bankalar düştü)
**Tespit:** Korelasyonsuz varlıklar aniden korelasyon kazanıyor. Piyasa geneli satış.
**Uyarı işaretleri:**
- VIX ani spike
- SPY/QQQ büyük düşüş
- Kredi piyasasında stres
**Kural:** SPY günde %2'den fazla düşünce tüm yeni girişler durdurulur. Açık pozisyonlar yarıya indirilir.

---

## KATEGORİ 8: SİSTEM HATASI
> Modelin kendi ürettiği hatalar

### 8.1 Overfitting — Geçmişe Mükemmel, Geleceğe Kör
**Tanım:** Sistem geçmiş dataya çok iyi fit oldu. Yeni data gelince çalışmadı.
**Tespit:** Paper trading performansı backtest performansından %50+ düşük.
**Kural:** Her strateji en az 6 ay out-of-sample (hiç görülmemiş data) testini geçmeden live'a geçmez.

---

### 8.2 Veri Kalitesi Hatası
**Ne olur:** Yanlış, gecikmiş veya eksik veri sisteme girdi. Karar bozuk inputa göre verildi.
**Tespit:** Karar sonrası log'a bakıldığında input verisi hatalı görüldü.
**Kural:** Her veri kaynağı için freshness ve sanity check zorunlu. Stale data → giriş yok.

---

### 8.3 Model Güven Fazlası
**Ne olur:** Sistem %95 güven skoru verdi. Sistem yanlıştı. Güven skoru kalibre değil.
**Tespit:** Yüksek güven skorlu trade'ler win rate'i düşük.
**Kural:** Güven skoru kalibrasyonu ayda bir yapılır. Tahmin ettiği güven ile gerçek win rate karşılaştırılır.

---

## ÖZET — KAYIP ÖNLEME HİYERARŞİSİ

```
ÖNCELİK 1 — KESİN KURALLAR (asla çiğnenmez)
─────────────────────────────────────────────
□ Günlük %2 kayıp limiti aşıldı → Sistem durur
□ FOMC günü yeni giriş yok
□ Earnings 48 saat öncesi yeni giriş yok
□ VIX > 35 yeni giriş yok
□ SPY günde %2 düşünce yeni giriş yok

ÖNCELİK 2 — GÜÇLÜ FİLTRELER (ezici çoğunlukta uygulanır)
────────────────────────────────────────────────────────────
□ Majör makro veri günü yeni giriş yok
□ ADX < 20 iken momentum stratejisi yok
□ Üst timeframe ile çelişen giriş yok
□ Dark pool konfirmasyonu olmadan sosyal pump'a giriş yok
□ Portföy korelasyonu > 0.6 iken yeni giriş yok

ÖNCELİK 3 — AĞIRLIK AZALTMA (koşullu)
───────────────────────────────────────
□ VIX > 28 → Pozisyon büyüklüğü %50
□ Hacim ortalamanın %50 altında → Pozisyon %50
□ Sinyal win rate %50 altında → Sinyal ağırlığı %50
□ Gray rhino skoru yüksek → Tüm pozisyonlar %50
□ Narrative ters → Güven skoru %30 azalt
```

---

## LEARNING LOOP — Bu Belge Nasıl Büyür

```
Trade kapanır (zarar)
     ↓
Otomatik sınıflandırma (hangi kategori?)
     ↓
Hafıza kontrolü (daha önce bu kategoride kayıp var mı?)
     ↓
     Hayır → Yeni kayıp modu keşfedildi → Bu belgeye eklenir
     Evet  → Kural çalışmıyor mu? → Kural güncellenir
     ↓
Her ay: Hangi kategoride en çok kayıp var?
     → O kategori öncelikli iyileştirme hedefi
```

---

*Bu belge yaşayan bir dokümandır. Her kayıptan sonra güncellenir.*
*Son güncelleme: Sistem başlangıcında oluşturuldu.*
*Sonraki güncelleme: İlk 50 paper trade tamamlandığında.*
