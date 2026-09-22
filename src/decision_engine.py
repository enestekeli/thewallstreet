"""
Decision Engine - Scoring system and final decision validator
"""
from typing import Dict
import logging

logger = logging.getLogger(__name__)


def calculate_scores(analysis: Dict, config: Dict) -> Dict[str, any]:
    """
    Calculate long/short scores based on all analysis results
    n8n node: 'Karar Botu'
    
    This implements the exact scoring logic from n8n workflow
    """
    long_score = 0
    short_score = 0
    
    # RSI
    if analysis.get('rsi_label') == "AŞIRI SATIM":
        long_score += 1
    if analysis.get('rsi_label') == "AŞIRI ALIM":
        short_score += 1
    
    # Trend (ChatGPT + EMA)
    if analysis.get('trend') == "YUKARI":
        long_score += 1
    if analysis.get('trend') == "AŞAĞI":
        short_score += 1
    if analysis.get('trend_multi') == "YUKARI":
        long_score += 1
    if analysis.get('trend_multi') == "AŞAĞI":
        short_score += 1
    
    # MACD
    macd_status = analysis.get('macd_status', 'YOK')
    if macd_status == "KESİŞME ÜSTÜ":
        long_score += 1
    if macd_status == "KESİŞME ALTI":
        short_score += 1
    
    # Hacim (ChatGPT)
    if analysis.get('volume') == "HACİM ARTIYOR":
        long_score += 1
    if analysis.get('volume') == "HACİM AZALIYOR":
        short_score += 1
    
    # Momentum
    if analysis.get('momentum') == "YUKARI":
        long_score += 1
    if analysis.get('momentum') == "AŞAĞI":
        short_score += 1
    
    # Destek/Direnç
    if analysis.get('support_resistance') == "DESTEKTE":
        long_score += 1
    if analysis.get('support_resistance') == "DİRENÇTE":
        short_score += 1
    
    # Bollinger Bands
    if analysis.get('bollinger_status') == "AŞIRI SATIM":
        long_score += 1
    if analysis.get('bollinger_status') == "AŞIRI ALIM":
        short_score += 1
    
    # ATR (volatilite riski)
    if analysis.get('atr_label') == "ÇOK YÜKSEK":
        long_score -= 1
        short_score -= 1
    
    # Hacim Spike (whale activity riski)
    if analysis.get('whale_spike'):
        long_score -= 1
        short_score -= 1
    
    # Multi-Timeframe RSI
    if analysis.get('rsi_multi') == "AŞIRI SATIM":
        long_score += 1
    if analysis.get('rsi_multi') == "AŞIRI ALIM":
        short_score += 1
    
    # Volatilite risk filtresi
    if analysis.get('volatility') == "VOLATİL":
        long_score -= 1
        short_score -= 1
    
    # Sentiment (ChatGPT)
    if analysis.get('sentiment') == "pozitif":
        long_score += 1
    if analysis.get('sentiment') == "negatif":
        short_score += 1
    
    # BTC/ETH Korelasyon
    if analysis.get('correlation') == "AYNI":
        long_score += 1
    if analysis.get('correlation') == "ZIT":
        long_score -= 1
        short_score -= 1
    
    # Orderbook Duvar
    if analysis.get('orderbook_wall') == "BÜYÜK ALIŞ":
        long_score += 1
    if analysis.get('orderbook_wall') == "BÜYÜK SATIŞ":
        short_score += 1
    
    # Mum Fitil Filtresi
    if analysis.get('wick_filter'):
        long_score -= 1
        short_score -= 1
    
    # Fear & Greed Index
    fng = analysis.get('fear_greed', 'nötr')
    if fng == "aşırı korku":
        short_score += 1
    if fng == "aşırı açgözlülük":
        long_score += 1
    if fng in ["korku", "açgözlülük"]:
        long_score -= 1
        short_score -= 1
    
    # Pump/Dump Filtresi
    if analysis.get('pump_dump'):
        long_score -= 1
        short_score -= 1
    
    # Funding Rate (crowd sentiment)
    crowd = analysis.get('funding_rate_status', 'nötr')
    if crowd == "aşırı long":
        short_score += 1
    if crowd == "aşırı short":
        long_score += 1
    if crowd != "nötr":
        long_score -= 1
        short_score -= 1
    
    # Final decision based on scores
    min_threshold = config.get('min_score_threshold', 8)
    action = "BEKLE"
    
    if long_score >= min_threshold and long_score > short_score:
        action = "LONG"
    elif short_score >= min_threshold and short_score > long_score:
        action = "SHORT"
    
    logger.info(f"Scoring - Long: {long_score}, Short: {short_score}, Action: {action}")
    
    return {
        "long_score": long_score,
        "short_score": short_score,
        "action": action
    }


def validate_decision(code_decision: str, gpt_decision: str) -> str:
    """
    Validate final decision - code must agree with GPT
    n8n node: 'Final Karar Node'
    
    Only execute trade if both agree on LONG or SHORT
    """
    if code_decision == gpt_decision and code_decision in ["LONG", "SHORT"]:
        logger.info(f"✅ Decision validated: {code_decision}")
        return code_decision
    else:
        logger.info(f"❌ No consensus - Code: {code_decision}, GPT: {gpt_decision} -> BEKLE")
        return "BEKLE"


def interpret_macd(macd: float, signal: float) -> str:
    """Helper to interpret MACD signal"""
    if macd > signal:
        return "KESİŞME ÜSTÜ"
    elif macd < signal:
        return "KESİŞME ALTI"
    else:
        return "YOK"


def classify_rsi(rsi: float, oversold: int = 30, overbought: int = 70) -> str:
    """Helper to classify RSI value"""
    if rsi < oversold:
        return "AŞIRI SATIM"
    elif rsi > overbought:
        return "AŞIRI ALIM"
    else:
        return "NÖTR"
