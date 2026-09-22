"""
Alpaca Trading Client
Handles order execution for US Equities via Alpaca API
"""
import logging
from typing import Dict, Any
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, TakeProfitRequest, StopLossRequest
from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass
from config import config

logger = logging.getLogger(__name__)

class AlpacaTradingClient:
    """Alpaca Trading API client"""
    
    def __init__(self, api_key: str, secret: str, base_url: str):
        # Determine if it's paper trading based on URL
        self.paper = "paper" in base_url
        self.client = TradingClient(api_key, secret, paper=self.paper)
    
    def calculate_position_size(self, usd_amount: float, entry_price: float) -> float:
        """Calculate position size in fractional shares"""
        # Alpaca allows fractional shares down to 4 decimal places
        size = usd_amount / entry_price
        return round(size, 4)
    
    def calculate_tp_sl_prices(self, entry_price: float, action: str, tp_percent: float, sl_percent: float) -> Dict[str, float]:
        """Calculate TP/SL prices based on percentages"""
        # Note: action here is always relative to what we BOUGHT (Long stock or Long Inverse ETF)
        # We always BUY in cash accounts, so TP is always above entry, SL is always below.
        tp_price = entry_price * (1 + tp_percent / 100)
        sl_price = entry_price * (1 - sl_percent / 100)
        
        return {
            "tp_price": round(tp_price, 2),
            "sl_price": round(sl_price, 2)
        }
    
    def execute_trade(self, action: str, entry_price: float, usd_amount: float, 
                      tp_percent: float, sl_percent: float, symbol: str) -> Dict[str, Any]:
        """
        Full trade execution: Market BUY + Bracket OCO (TP/SL)
        In a Cash Account, we ALWAYS Buy. If the original action was SHORT, 
        the orchestrator will pass the Inverse ETF symbol here, and we still BUY it.
        """
        # Calculate fractional qty
        qty = self.calculate_position_size(usd_amount, entry_price)
        
        # Calculate Bracket prices
        tp_sl = self.calculate_tp_sl_prices(entry_price, action, tp_percent, sl_percent)
        
        # Prepare bracket order request
        market_order_data = MarketOrderRequest(
            symbol=symbol,
            qty=qty,
            side=OrderSide.BUY,
            time_in_force=TimeInForce.GTC,  # Good Till Cancelled
            order_class=OrderClass.BRACKET,
            take_profit=TakeProfitRequest(limit_price=tp_sl['tp_price']),
            stop_loss=StopLossRequest(stop_price=tp_sl['sl_price'])
        )
        
        try:
            # Submit order
            logger.info(f"Submitting Alpaca Bracket Order: BUY {qty} of {symbol}")
            order = self.client.submit_order(order_data=market_order_data)
            
            logger.info(f"Order placed successfully. ID: {order.id}")
            
            return {
                "success": True,
                "order_id": str(order.id),
                "symbol": symbol,
                "entry_price": entry_price,
                "tp_price": tp_sl['tp_price'],
                "sl_price": tp_sl['sl_price'],
                "size": qty
            }
        except Exception as e:
            logger.error(f"Error placing Alpaca order: {e}")
            return {
                "success": False,
                "error": str(e)
            }
