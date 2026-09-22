"""
OpenAI integration for AI-powered analysis
"""
import os
from typing import List, Dict
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)


class AIAnalyzer:
    """OpenAI-powered market analyzer"""
    
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-3.5-turbo"
    
    def analyze_support_resistance(self, prices: List[float]) -> str:
        """
        Analyze support/resistance levels using AI
        n8n node: 'Destek Direnç'
        """
        prices_str = ', '.join([str(p) for p in prices])
        
        prompt = f"""Son 200 adet 1 dakikalık BTC kapanış fiyatı:  
{prices_str}

Fiyat son zamanlarda belirli seviyelerde birkaç kez duraksadı mı?

Eğer fiyat şu anda son zamanlarda birkaç kez test edilen bir alt seviyeye yakınsa: DESTEKTE  
Üst seviyeye yakınsa: DİRENÇTE  
Hiçbiri değilse: NÖTR

Sadece şu üç cevaptan birini ver:  
DESTEKTE / DİRENÇTE / NÖTR
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            result = response.choices[0].message.content.strip()
            logger.info(f"Support/Resistance: {result}")
            return result
        except Exception as e:
            logger.error(f"Error in support/resistance analysis: {e}")
            return "NÖTR"
    
    def analyze_rsi_trend_volume(self, prices: List[float], volumes: List[float]) -> Dict[str, str]:
        """
        Analyze RSI, Trend, Volume, Volatility using AI
        n8n node: 'ChatGPT RSI/Trend/Hacim Yorumcusu'
        """
        prices_str = ', '.join([str(p) for p in prices])
        volumes_str = ', '.join([str(v) for v in volumes])
        
        prompt = f"""Son 200 adet 1 dakikalık kapanış fiyatı:  
{prices_str}

Son 200 adet hacim verisi:  
{volumes_str}

Aşağıdaki 4 analizi birbirinden bağımsız yap.  
Yorum yapma. Açıklama yazma. Sadece sonucu ver:

1. RSI:  
- RSI > 70 → AŞIRI ALIM  
- RSI < 30 → AŞIRI SATIM  
- Diğer durum → NÖTR

2. TREND:  
- MA50 > MA200 → YUKARI  
- Değilse → AŞAĞI

3. HACİM:  
- Son 20 hacim ortalaması, önceki 20 ortalamadan büyükse → HACİM ARTIYOR  
- Küçükse → HACİM AZALIYOR  
- Yakınsa → HACİM STABİL

4. VOLATİLİTE:  
- Son 200 mumu değerlendir  
- Eğer birçok mumda ani, sert yükseliş/düşüş varsa → VOLATİL  
- Fiyat dar bantta hareket ediyorsa → STABİL

Cevap formatı şu olacak:
RSI: ...
TREND: ...
HACİM: ...
VOLATİLİTE: ...

Başka hiçbir şey yazma.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            content = response.choices[0].message.content.strip()
            
            # Parse response
            lines = content.split('\n')
            result = {}
            for line in lines:
                if ':' in line:
                    key, value = line.split(':', 1)
                    result[key.strip().lower()] = value.strip()
            
            logger.info(f"RSI/Trend/Volume analysis: {result}")
            return result
        except Exception as e:
            logger.error(f"Error in RSI/Trend/Volume analysis: {e}")
            return {
                "rsi": "NÖTR",
                "trend": "NÖTR",
                "hacim": "HACİM STABİL",
                "volatilite": "STABİL"
            }
    
    def analyze_sentiment(self, candles: List[Dict]) -> str:
        """
        Analyze market sentiment from candles
        n8n node: 'ChatGPT Sentiment'
        """
        prices = [c['close'] for c in candles[:20]]
        volumes = [c['volume'] for c in candles[:20]]
        
        prices_str = ', '.join([str(p) for p in prices])
        volumes_str = ', '.join([str(v) for v in volumes])
        
        prompt = f"""Aşağıda son 20 mumun fiyat, hacim ve mum (OHLC) bilgileri verilmiştir.
Tüm bu verilere bakarak, piyasanın şu anki psikolojisini tek kelimeyle değerlendir:
Cevabın sadece "pozitif", "negatif" veya "nötr" olsun.

Kapanış Fiyatları: {prices_str}
Hacimler: {volumes_str}
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            result = response.choices[0].message.content.strip().lower()
            logger.info(f"Sentiment: {result}")
            return result
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return "nötr"
    
    def calculate_tp_sl_ratios(self, analysis_data: Dict) -> Dict[str, float]:
        """
        Calculate TP/SL ratios using AI
        n8n node: 'TP SL Oran Belirleyici'
        """
        prompt = f"""Aşağıdaki piyasa analizlerine göre BTC için ideal Take-Profit (TP) ve Stop-Loss (SL) oranlarını yüzde olarak belirle:

Trend: {analysis_data.get('trend', 'NÖTR')}
RSI: {analysis_data.get('rsi', 'NÖTR')}
MACD: {analysis_data.get('macd', 'NÖTR')}
Destek / Direnç: {analysis_data.get('support_resistance', 'NÖTR')}
Hacim: {analysis_data.get('volume', 'HACİM STABİL')}
Volatilite: {analysis_data.get('volatility', 'STABİL')}

Sadece bu formatta cevap ver:  
TP: %x – SL: %y  
Başka hiçbir şey yazma.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            content = response.choices[0].message.content.strip()
            
            # Parse: "TP: %2 – SL: %1"
            import re
            tp_match = re.search(r'TP:\s*%?(\d+\.?\d*)', content, re.IGNORECASE)
            sl_match = re.search(r'SL:\s*%?(\d+\.?\d*)', content, re.IGNORECASE)
            
            tp = float(tp_match.group(1)) if tp_match else 1.0
            sl = float(sl_match.group(1)) if sl_match else 1.0
            
            logger.info(f"TP/SL ratios: TP={tp}%, SL={sl}%")
            return {"tp_percent": tp, "sl_percent": sl}
        except Exception as e:
            logger.error(f"Error calculating TP/SL: {e}")
            return {"tp_percent": 1.0, "sl_percent": 1.0}
    
    def get_final_decision(self, analysis_results: Dict) -> Dict[str, str]:
        """
        Get final trading decision from GPT
        n8n node: 'GPT Karar'
        """
        prompt = f"""Aşağıda çeşitli algoritmik analizlerden elde edilen sonuçlar var.

Her analiz için mevcut değer:
{analysis_results}

Sen sadece TEK KELİME ile karar ver: "LONG", "SHORT" veya "BEKLE".
Eğer açıklama eklersen, sadece bir cümle olsun.  
Başka öneri veya olasılık yazma.

Yanıt formatı:
Karar: [tek kelime]
Sebep: [bir cümle]

Örnek:
Karar: BEKLE
Sebep: Tüm sinyaller zayıf ve belirsizlik yüksek.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            content = response.choices[0].message.content.strip()
            lines = content.split('\n')
            
            decision = "BEKLE"
            reason = ""
            
            for line in lines:
                if line.startswith("Karar:"):
                    decision = line.split(":", 1)[1].strip().upper()
                elif line.startswith("Sebep:"):
                    reason = line.split(":", 1)[1].strip()
            
            logger.info(f"GPT Decision: {decision} - {reason}")
            return {"decision": decision, "reason": reason}
        except Exception as e:
            logger.error(f"Error getting GPT decision: {e}")
            return {"decision": "BEKLE", "reason": "AI analysis failed"}
