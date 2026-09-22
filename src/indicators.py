"""
Technical Indicators Calculator
Implements RSI, MACD, Bollinger Bands, ATR, EMA, Momentum
"""
from typing import List, Dict
import numpy as np


def calculate_rsi(prices: List[float], period: int = 14) -> float:
    """
    Calculate RSI (Relative Strength Index)
    n8n node: 'RSI Hesapla'
    """
    if len(prices) < period + 1:
        return 50.0
    
    gains = 0.0
    losses = 0.0
    
    for i in range(1, period + 1):
        diff = prices[-i] - prices[-i - 1]
        if diff >= 0:
            gains += diff
        else:
            losses -= diff
    
    avg_gain = gains / period
    avg_loss = losses / period
    
    if avg_loss == 0:
        return 100.0
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return round(rsi, 2)


def calculate_ema(prices: List[float], period: int) -> float:
    """Calculate Exponential Moving Average"""
    if len(prices) < period:
        return sum(prices) / len(prices)
    
    k = 2 / (period + 1)
    ema = sum(prices[:period]) / period
    
    for i in range(period, len(prices)):
        ema = prices[i] * k + ema * (1 - k)
    
    return ema


def calculate_macd(prices: List[float], fast: int = 12, slow: int = 26) -> Dict[str, float]:
    """
    Calculate MACD (Moving Average Convergence Divergence)
    n8n node: 'MACD Hesapla'
    """
    if len(prices) < slow:
        return {"macd": 0.0, "signal": 0.0}
    
    ema12 = calculate_ema(prices, fast)
    ema26 = calculate_ema(prices, slow)
    macd = ema12 - ema26
    
    # Simplified signal line (MACD'nin yaklaşık 9 EMA'sı)
    signal = macd * 0.9 + macd * 0.1
    
    return {
        "macd": round(macd, 4),
        "signal": round(signal, 4)
    }


def calculate_bollinger_bands(prices: List[float], period: int = 20, std_dev: int = 2) -> Dict[str, float]:
    """
    Calculate Bollinger Bands
    n8n node: 'Bollinger Bands Hesapla'
    """
    if len(prices) < period:
        avg = sum(prices) / len(prices)
        return {
            "upper": avg,
            "lower": avg,
            "avg": avg,
            "last": prices[-1],
            "status": "NÖTR"
        }
    
    recent = prices[-period:]
    avg = sum(recent) / period
    
    variance = sum((p - avg) ** 2 for p in recent) / period
    std = variance ** 0.5
    
    upper = avg + (std_dev * std)
    lower = avg - (std_dev * std)
    last = prices[-1]
    
    status = "NÖTR"
    if last >= upper:
        status = "AŞIRI ALIM"
    elif last <= lower:
        status = "AŞIRI SATIM"
    
    return {
        "upper": round(upper, 2),
        "lower": round(lower, 2),
        "avg": round(avg, 2),
        "last": round(last, 2),
        "status": status
    }


def calculate_atr(candles: List[Dict], period: int = 14) -> Dict[str, any]:
    """
    Calculate ATR (Average True Range)
    n8n node: 'ATR Hesapla'
    """
    if len(candles) < period:
        return {"atr": 0.0, "label": "NORMAL"}
    
    recent = candles[:period]
    tr_sum = 0.0
    
    for i in range(1, len(recent)):
        prev_close = recent[i-1]['close']
        tr = max(
            recent[i]['high'] - recent[i]['low'],
            abs(recent[i]['high'] - prev_close),
            abs(recent[i]['low'] - prev_close)
        )
        tr_sum += tr
    
    atr = tr_sum / (len(recent) - 1)
    label = "ÇOK YÜKSEK" if atr > 200 else "NORMAL"
    
    return {
        "atr": round(atr, 2),
        "label": label
    }


def calculate_momentum(prices: List[float], period: int = 10) -> Dict[str, any]:
    """
    Calculate price momentum
    n8n node: 'Momentum'
    """
    if len(prices) < period:
        return {"pct_change": 0.0, "momentum": "NÖTR"}
    
    pct_change = ((prices[-1] - prices[-period]) / prices[-period]) * 100
    
    momentum = "NÖTR"
    if pct_change > 1.5:
        momentum = "YUKARI"
    elif pct_change < -1.5:
        momentum = "AŞAĞI"
    
    return {
        "pct_change": round(pct_change, 2),
        "momentum": momentum
    }
