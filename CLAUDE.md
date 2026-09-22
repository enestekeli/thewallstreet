# CLAUDE.md

Bu dosya, Claude Code'un bu repoda çalışırken başvuracağı rehber dosyadır.

## Proje Özeti

n8n tabanlı BTC/OKX workflow'undan Python/Alpaca'ya taşınmış ABD hisse senedi algoritmik trading botu. Belirli aralıklarla tam bir analiz döngüsü çalıştırır ve Alpaca API üzerinden bracket order (market buy + TP/SL) gönderir.

**Varsayılan sembol:** `NVDA` (long) / `NVDD` (short sinyali için inverse ETF)
**Cash account mantığı:** Bot hiçbir zaman açığa satış yapmaz. SHORT sinyalinde inverse ETF'i satın alır.

## Botu Çalıştırma

```bash
# Proje kök dizininden
cd "C:\Users\Windows\Desktop\The Wall Street"
pip install -r requirements.txt
cp .env.example .env  # gerçek credentials'ları gir
python src/main.py
```

**Her zaman `ENABLE_LIVE_TRADING=false` ile başla** (varsayılan). Bu ayar tüm analiz pipeline'ını çalıştırır ama gerçek emir göndermez. Davranışından emin olduğunda `true` yapılabilir.

Loglar `trading_bot.log` dosyasına ve konsola yazılır.

## Yapılandırma

İki katmanlı config:
- **`config/config.yaml`** — indikatör parametreleri, risk filtresi eşikleri, karar skoru eşiği (`min_score_threshold: 8`), zamanlayıcı aralığı
- **`.env`** — API credentials ve runtime toggle'ları (`ENABLE_LIVE_TRADING`, `SYMBOL`, `INVERSE_SYMBOL`, `TRADE_AMOUNT_USD`)

`src/config.py` tek bir `config` singleton'ı sunar. YAML değerlerine `config.indicators`, `config.risk_filters` vb. ile erişilir; `.env` değerleri `os.getenv()` sarmalayan property'ler üzerinden okunur.

## Mimari

Tam analiz döngüsü `TradingOrchestrator.run_full_analysis()` (`src/orchestrator.py`) içinde çalışır, ardından `execute_trade_if_needed()` devreye girer. Altı faz:

1. **Veri Toplama** (`src/fetchers.py`) — `AlpacaFetcher`, `alpaca-py` üzerinden 1m/5m/15m mum verisi ve anlık fiyat çeker. `FearGreedFetcher`, alternative.me API'sini kullanır (kripto tabanlı; bilinen bir kısıtlama).

2. **Teknik İndikatörler** (`src/indicators.py`) — RSI, MACD, Bollinger Bantları, ATR, Momentum, EMA'nın saf Python/NumPy implementasyonları.

3. **Risk Filtreleri** (`src/analyzers.py`) — Whale spike, pump/dump, fitil filtresi, zaman filtresi için durumsuz fonksiyonlar. **Not:** `analyze_time_filter` şu an UTC+3 kullanıyor; ABD piyasa saatleri (09:30–16:00 EST) için güncellenmesi gerekiyor. `analyze_orderbook_walls`, `analyze_btc_eth_correlation`, `analyze_funding_rate` implemente edilmiş ama orchestrator'dan çağrılmıyor (ölü kod).

4. **AI Analizi** (`src/ai_analyzer.py`) — `AIAnalyzer`, OpenAI GPT-3.5-turbo sarmalıyor. Her döngüde 3–4 ayrı API çağrısı yapılır: destek/direnç, RSI/trend/hacim/volatilite, sentiment, TP/SL oranları. Promptlar Türkçe yazılmış. Hata durumunda tüm analizler nötr değer döner.

5. **Karar Motoru** (`src/decision_engine.py`) — `calculate_scores()`, 15+ sinyal üzerinden long/short puanı biriktirir. Trade, yalnızca şu iki koşul sağlandığında açılır:
   - Kazanan puan ≥ `min_score_threshold` (varsayılan: 8)
   - Hem kod kararı HEM DE GPT kararı (`require_gpt_consensus: true`) LONG veya SHORT'ta uzlaşıyor

6. **Trade Execution** (`src/trading_client.py`) — `AlpacaTradingClient`, `alpaca-py` üzerinden bracket market order (OCO: market buy + limit TP + stop SL) gönderir. Kesirli hisse desteği var.

Bildirimler: `src/telegram_notifier.py` (Telegram) ve `src/sheets_logger.py` (Google Sheets) yalnızca başarılı trade'lerde tetiklenir.

## Eksik Bağımlılık

`requirements.txt` dosyasında `alpaca-py` **bulunmuyor** — ayrıca yüklenmesi gerekiyor:
```bash
pip install alpaca-py pytz
```

Google Sheets auth, `config/google_credentials.json` yolundaki bir servis hesabı JSON'ına ihtiyaç duyar (repoya eklenmemiş).

## Karar Skoru Etiketleri

Tüm skorlama sinyalleri Türkçe string literal kullanır. Temel değerler:
- RSI: `AŞIRI SATIM` / `AŞIRI ALIM` / `NÖTR`
- Trend: `YUKARI` / `AŞAĞI`
- MACD: `KESİŞME ÜSTÜ` / `KESİŞME ALTI`
- Hacim: `HACİM ARTIYOR` / `HACİM AZALIYOR` / `HACİM STABİL`
- Final aksiyon: `LONG` / `SHORT` / `BEKLE`

## Bilinen Eksiklikler / Devam Eden İşler

- `config/config.yaml` hâlâ `BTC-USDT-SWAP` ve `position_size_usdt` içeriyor (OKX dönemi kalıntısı) — bunlar kod tarafından kullanılmıyor, `.env` değerleri geçerli
- Zaman filtresi UTC+3 tabanlı; ABD piyasa saatleri henüz uygulanmadı
- `FearGreedFetcher` kripto sentiment API kullanıyor; saf hisse senedi sentiment kaynağı bağlı değil
- `analyze_orderbook_walls`, `analyze_btc_eth_correlation`, `analyze_funding_rate` — implemente edilmiş ama orchestrator'dan çağrılmıyor
