# BTC Trading Orchestrator - Python MVP

Otomatik BTC trading botu. n8n workflow'undan Python'a dönüştürülmüş MVP versiyonu.

## 🎯 Özellikler

- **Teknik İndikatörler**: RSI, MACD, Bollinger Bands, ATR, Momentum
- **Çoklu Zaman Dilimi**: 1m, 5m, 15m analiz
- **AI Destekli Analiz**: OpenAI GPT-3.5 ile sentiment, destek/direnç, TP/SL
- **Risk Filtreleri**: Pump/dump, wick, whale spike, volatilite filtreleri
- **Otomatik Trading**: OKX API ile market order + TP/SL
- **Bildirimler**: Telegram + Google Sheets loglama
- **Scheduler**: Her 10 dakikada otomatik analiz

## 📋 Gereksinimler

- Python 3.8+
- OKX hesabı ve API keys
- OpenAI API key
- Telegram bot token
- Google Sheets API credentials

## 🚀 Kurulum

### 1. Dependencies Yükle

```bash
pip install -r requirements.txt
```

### 2. Environment Variables Ayarla

`.env.example` dosyasını `.env` olarak kopyalayın ve bilgilerinizi girin:

```bash
cp .env.example .env
```

`.env` dosyasını düzenleyin:

```env
OKX_API_KEY=your_api_key
OKX_SECRET=your_secret
OKX_PASSPHRASE=your_passphrase

OPENAI_API_KEY=your_openai_key

TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

GOOGLE_SHEETS_CREDENTIALS_PATH=./config/google_credentials.json
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id

# Güvenli başlangıç için false
ENABLE_LIVE_TRADING=false
```

### 3. Google Sheets Credentials

Google Cloud Console'dan service account oluşturun ve JSON credentials dosyasını `config/google_credentials.json` olarak kaydedin.

### 4. Botu Çalıştır

```bash
cd "c:\Users\Windows\Desktop\btc trade"
python src/main.py
```

## ⚙️ Konfigürasyon

`config/config.yaml` dosyasından bot parametrelerini ayarlayabilirsiniz:

- Schedule interval (varsayılan: 10 dakika)
- Indicator parametreleri (RSI period, MACD periods, vb.)
- Risk filter thresholds
- Decision engine skorlama eşiği

## 🛡️ Güvenlik

**ÖNEMLİ:** İlk çalıştırmada mutlaka `ENABLE_LIVE_TRADING=false` yapın!

Bot simülasyon modunda çalışacak ve:
- Tüm analizleri yapacak
- Karar verecek
- Ama gerçek trade AÇMAYACAK
- Sadece logları göreceksiniz

Kendinize güvendiğinizde `ENABLE_LIVE_TRADING=true` yapabilirsiniz.

## 📊 Workflow

1. **Veri Toplama**: OKX, Binance, Fear & Greed API
2. **İndikatör Hesaplama**: RSI, MACD, Bollinger, ATR, Momentum
3. **Risk Filtreleri**: Pump/dump, wick, whale spike kontrolü
4. **AI Analizi**: GPT-3.5 ile sentiment, destek/direnç
5. **Karar Motoru**: 20+ kural ile puanlama sistemi
6. **Konsensus**: Code + GPT kararı uyuşmalı
7. **Trade Execution**: Market order + TP/SL
8. **Bildirim**: Telegram + Google Sheets

## 📁 Proje Yapısı

```
btc-trading-orchestrator/
├── src/
│   ├── main.py              # Entry point
│   ├── orchestrator.py      # Ana workflow motoru
│   ├── config.py            # Konfigürasyon
│   ├── indicators.py        # Teknik indikatörler
│   ├── fetchers.py          # API veri çekiciler
│   ├── analyzers.py         # Analiz fonksiyonları
│   ├── ai_analyzer.py       # OpenAI entegrasyonu
│   ├── decision_engine.py   # Karar motoru
│   ├── trading_client.py    # OKX trading client
│   ├── telegram_notifier.py # Telegram bot
│   └── sheets_logger.py     # Google Sheets logger
├── config/
│   ├── config.yaml          # Bot konfigürasyonu
│   └── google_credentials.json # Google API credentials
├── .env                     # Environment variables
├── requirements.txt         # Python dependencies
└── README.md
```

## 🔧 Test

İlk çalıştırmada logları iyice izleyin:

```bash
python src/main.py
```

Konsolda şunları göreceksiniz:
- Veri toplama
- İndikatör değerleri
- AI analizleri
- Puanlama (long/short)
- Final karar (LONG/SHORT/BEKLE)

## 📝 Notlar

- n8n workflow'unun 1:1 Python karşılığı
- Tüm node'lar kaynak kodda işaretli
- Aynı puanlama sistemi
- Aynı GPT promptları
- Aynı karar mekanizması

## ⚠️ Disclaimer

Bu bot eğitim amaçlıdır. Gerçek parayla kullanmadan önce iyice test edin. Kripto trading risklidir!

## 📞 Support

Sorularınız için: [GitHub Issues](https://github.com)

---

**Yapımcı:** n8n → Python Migration MVP
**Versiyon:** 1.0.0
**Lisans:** MIT
