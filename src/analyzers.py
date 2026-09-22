"""
Analysis modules: filters, multi-timeframe, correlation, etc.
"""
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


def analyze_volume_spike(candles: List[Dict], threshold: float = 1.3) -> bool:
    """
    Detect whale volume spikes
    n8n node: 'Hacim Spike'
    """
    if len(candles) < 20:
        return False
    
    recent_20 = candles[:20]
    volumes = [c['volume'] for c in recent_20]
    
    avg1 = sum(volumes[:10]) / 10
    avg2 = sum(volumes[10:20]) / 10
    
    return avg1 > avg2 * threshold


def analyze_pump_dump(candles: List[Dict], threshold_percent: float = 5.0) -> Dict[str, any]:
    """
    Detect pump/dump patterns
    n8n node: 'Pump Dump Filtresi'
    """
    if len(candles) < 10:
        return {"pump_dump": False, "pct_move": 0.0}
    
    recent_10 = candles[:10]
    prices = [c['close'] for c in recent_10]
    
    max_price = max(prices)
    min_price = min(prices)
    pct_move = ((max_price - min_price) / min_price) * 100
    
    return {
        "pump_dump": pct_move >= threshold_percent,
        "pct_move": round(pct_move, 2)
    }


def analyze_wick_filter(candles: List[Dict], wick_to_body_ratio: float = 2.0) -> bool:
    """
    Filter out candles with long wicks
    n8n node: 'Mum Fitil Filtresi'
    """
    if len(candles) < 3:
        return False
    
    for candle in candles[:3]:
        open_price = candle['open']
        close_price = candle['close']
        high = candle['high']
        low = candle['low']
        
        body = abs(open_price - close_price)
        upper_wick = high - max(open_price, close_price)
        lower_wick = min(open_price, close_price) - low
        
        if upper_wick > body * wick_to_body_ratio or lower_wick > body * wick_to_body_ratio:
            return True
    
    return False


def analyze_time_filter(exclude_weekends: bool = True, exclude_hours: List[int] = None) -> Dict[str, any]:
    """
    Check if current time is suitable for trading
    n8n node: 'Haftanın Zamanı'
    """
    from datetime import datetime
    
    now = datetime.utcnow()
    # UTC+3'e çevir
    hour = (now.hour + 3) % 24
    day = now.weekday()  # 0=Monday, 6=Sunday
    
    suitable = True
    
    # Weekend check
    if exclude_weekends and day in [5, 6]:  # Saturday=5, Sunday=6
        suitable = False
    
    # Hour check
    if exclude_hours and hour in exclude_hours:
        suitable = False
    
    return {
        "suitable": suitable,
        "hour": hour,
        "day": day
    }


def analyze_orderbook_walls(orderbook: Dict, ratio_threshold: float = 2.0) -> Dict[str, any]:
    """
    Analyze orderbook for bid/ask walls
    n8n node: 'Orderbook Duvar Analizi'
    """
    bids = orderbook.get('bids', [])
    asks = orderbook.get('asks', [])
    
    if not bids or not asks:
        return {"wall": "YOK", "max_bid": 0, "max_ask": 0}
    
    bid_volumes = [float(bid[1]) for bid in bids]
    ask_volumes = [float(ask[1]) for ask in asks]
    
    max_bid = max(bid_volumes) if bid_volumes else 0
    max_ask = max(ask_volumes) if ask_volumes else 0
    
    wall = "YOK"
    if max_bid > max_ask * ratio_threshold:
        wall = "BÜYÜK ALIŞ"
    elif max_ask > max_bid * ratio_threshold:
        wall = "BÜYÜK SATIŞ"
    
    return {
        "wall": wall,
        "max_bid": round(max_bid, 2),
        "max_ask": round(max_ask, 2)
    }


def analyze_btc_eth_correlation(btc_prices: List[float], eth_prices: List[float], lookback: int = 5) -> str:
    """
    Analyze BTC/ETH price correlation
    n8n node: 'BTC ETH Korelasyon'
    """
    if len(btc_prices) < lookback or len(eth_prices) < lookback:
        return "AYNI"
    
    btc_change = btc_prices[-1] - btc_prices[-lookback]
    eth_change = eth_prices[-1] - eth_prices[-lookback]
    
    if (btc_change > 0 and eth_change > 0) or (btc_change < 0 and eth_change < 0):
        return "AYNI"
    else:
        return "ZIT"


def analyze_fear_greed(value: int, config: Dict) -> str:
    """
    Classify Fear & Greed Index
    n8n node: 'Fear Greed Analiz'
    """
    if value <= config.get('extreme_fear_threshold', 24):
        return "aşırı korku"
    elif value <= config.get('fear_threshold', 49):
        return "korku"
    elif value <= config.get('greed_threshold', 74):
        return "açgözlülük"
    else:
        return "aşırı açgözlülük"


def analyze_funding_rate(rate: float, config: Dict) -> str:
    """
    Classify funding rate
    n8n node: 'Funding Rate Analiz'
    """
    extreme_long = config.get('extreme_long_threshold', 0.001)
    extreme_short = config.get('extreme_short_threshold', -0.001)
    
    if rate > extreme_long:
        return "aşırı long"
    elif rate < extreme_short:
        return "aşırı short"
    else:
        return "nötr"


def calculate_multi_timeframe_rsi(rsi_1m: float, rsi_15m: float) -> str:
    """
    Multi-timeframe RSI analysis
    n8n node: 'Multi-Timeframe RSI (1m + 15m)'
    """
    if rsi_1m < 30 and rsi_15m < 30:
        return "AŞIRI SATIM"
    elif rsi_1m > 70 and rsi_15m > 70:
        return "AŞIRI ALIM"
    else:
        return "NÖTR"


def calculate_multi_timeframe_trend(ema_5m: float, ema_15m: float) -> str:
    """
    Multi-timeframe trend analysis
    n8n node: 'Multi-Timeframe EMA/Trend (5m > 15m)'
    """
    if ema_5m > ema_15m:
        return "YUKARI"
    elif ema_5m < ema_15m:
        return "AŞAĞI"
    else:
        return "NÖTR"
