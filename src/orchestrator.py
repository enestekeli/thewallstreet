"""
Main Orchestrator - Workflow Engine
Implements the full n8n workflow in Python
"""
import logging
from typing import Dict, Any, List
from config import config
from fetchers import AlpacaFetcher, FearGreedFetcher
from indicators import (
    calculate_rsi, calculate_macd, calculate_bollinger_bands,
    calculate_atr, calculate_momentum, calculate_ema
)
from analyzers import (
    analyze_volume_spike, analyze_pump_dump, analyze_wick_filter,
    analyze_time_filter, analyze_fear_greed, calculate_multi_timeframe_rsi,
    calculate_multi_timeframe_trend
)
from ai_analyzer import AIAnalyzer
from decision_engine import calculate_scores, validate_decision, interpret_macd, classify_rsi
from trading_client import AlpacaTradingClient
from telegram_notifier import TelegramNotifier
from sheets_logger import SheetsLogger

logger = logging.getLogger(__name__)


class TradingOrchestrator:
    """Main orchestrator - coordinates the entire workflow"""
    
    def __init__(self):
        self.config = config
        
        # Initialize components
        self.ai = AIAnalyzer(api_key=config.openai_api_key)
        self.fetcher = AlpacaFetcher()
        self.trading_client = AlpacaTradingClient(
            api_key=config.alpaca_api_key,
            secret=config.alpaca_secret_key,
            base_url=config.alpaca_base_url
        )
        self.telegram = TelegramNotifier(
            bot_token=config.telegram_bot_token,
            chat_id=config.telegram_chat_id
        )
        self.sheets = SheetsLogger(
            credentials_path=config.google_sheets_credentials_path,
            spreadsheet_id=config.google_sheets_spreadsheet_id
        )
    
    def run_full_analysis(self) -> Dict[str, Any]:
        """
        Run complete market analysis workflow for US Equities
        """
        logger.info("=" * 60)
        logger.info("🚀 Starting full US Equity analysis cycle...")
        logger.info("=" * 60)
        
        # ===== PHASE 1: DATA COLLECTION =====
        logger.info("📊 Phase 1: Data Collection")
        symbol = self.config.symbol
        
        # Fetch candle data (1m, 5m, 15m)
        candles_1m = self.fetcher.fetch_candles(symbol, "1m", 200)
        candles_5m = self.fetcher.fetch_candles(symbol, "5m", 30)
        candles_15m = self.fetcher.fetch_candles(symbol, "15m", 30)
        
        if not candles_1m or not candles_5m or not candles_15m:
            logger.error("❌ Failed to fetch candle data. Exiting.")
            return {"final_action": "BEKLE", "analysis": {}, "error": "Data fetch failed (likely market closed)."}
            
        # Fetch other data
        quote = self.fetcher.fetch_latest_quote(symbol)
        fear_greed_value = FearGreedFetcher.fetch_fear_greed()
        
        # Process candles
        prices_1m = [c['close'] for c in candles_1m] 
        volumes_1m = [c['volume'] for c in candles_1m]
        
        entry_price = prices_1m[-1]  # Most recent close
        
        logger.info(f"Symbol: {symbol} | Current Price: ${entry_price}")
        logger.info(f"Fear & Greed: {fear_greed_value}")
        
        # ===== PHASE 2: TECHNICAL INDICATORS =====
        logger.info("📈 Phase 2: Calculating Indicators")
        
        rsi = calculate_rsi(prices_1m, self.config.indicators['rsi']['period'])
        rsi_label = classify_rsi(
            rsi, 
            self.config.indicators['rsi']['oversold'],
            self.config.indicators['rsi']['overbought']
        )
        
        macd_result = calculate_macd(prices_1m)
        macd_status = interpret_macd(macd_result['macd'], macd_result['signal'])
        
        bollinger = calculate_bollinger_bands(
            prices_1m,
            self.config.indicators['bollinger']['period'],
            self.config.indicators['bollinger']['std_dev']
        )
        
        atr_result = calculate_atr(candles_1m[-15:])
        momentum_result = calculate_momentum(prices_1m)
        
        # Multi-timeframe analysis
        prices_5m = [c['close'] for c in candles_5m]
        prices_15m = [c['close'] for c in candles_15m]
        
        rsi_15m = calculate_rsi(prices_15m, 14)
        rsi_multi = calculate_multi_timeframe_rsi(rsi, rsi_15m)
        
        ema_5m = calculate_ema(prices_5m, 9)
        ema_15m = calculate_ema(prices_15m, 21)
        trend_multi = calculate_multi_timeframe_trend(ema_5m, ema_15m)
        
        logger.info(f"RSI: {rsi:.2f} ({rsi_label})")
        logger.info(f"MACD: {macd_result['macd']} ({macd_status})")
        logger.info(f"Bollinger: {bollinger['status']}")
        logger.info(f"ATR: {atr_result['atr']} ({atr_result['label']})")
        logger.info(f"Momentum: {momentum_result['momentum']}")
        
        # ===== PHASE 3: RISK FILTERS =====
        logger.info("🛡️ Phase 3: Risk Filters")
        
        whale_spike = analyze_volume_spike(candles_1m, 
                                          self.config.risk_filters['whale_spike']['volume_ratio'])
        pump_dump_result = analyze_pump_dump(candles_1m,
                                            self.config.risk_filters['pump_dump']['threshold_percent'])
        wick_filter = analyze_wick_filter(candles_1m,
                                         self.config.risk_filters['wick_filter']['wick_to_body_ratio'])
        # NOTE: Using US Market Times now. Update config to exclude outside 09:30-16:00 EST.                                
        time_result = analyze_time_filter(
            self.config.risk_filters['time_filter']['exclude_weekends'],
            self.config.risk_filters['time_filter']['exclude_hours']
        )
        
        fear_greed_status = analyze_fear_greed(fear_greed_value, self.config.fear_greed)
        
        logger.info(f"Whale Spike: {whale_spike}")
        logger.info(f"Pump/Dump: {pump_dump_result['pump_dump']}")
        logger.info(f"Wick Filter: {wick_filter}")
        logger.info(f"Time Suitable: {time_result['suitable']}")
        logger.info(f"Fear & Greed: {fear_greed_status}")
        
        # ===== PHASE 4: AI Analysis =====
        logger.info("🤖 Phase 4: AI Analysis")
        
        support_resistance = self.ai.analyze_support_resistance(prices_1m)
        ai_rsi_trend = self.ai.analyze_rsi_trend_volume(prices_1m, volumes_1m)
        sentiment = self.ai.analyze_sentiment(candles_1m)
        
        logger.info(f"Support/Resistance: {support_resistance}")
        logger.info(f"AI RSI: {ai_rsi_trend.get('rsi', 'N/A')}")
        logger.info(f"AI Trend: {ai_rsi_trend.get('trend', 'N/A')}")
        logger.info(f"Sentiment: {sentiment}")
        
        # ===== PHASE 5: DECISION ENGINE =====
        logger.info("⚖️ Phase 5: Decision Engine")
        
        # Compile all analysis results
        analysis = {
            "rsi_label": rsi_label,
            "trend": ai_rsi_trend.get('trend', 'NÖTR'),
            "trend_multi": trend_multi,
            "macd_status": macd_status,
            "volume": ai_rsi_trend.get('hacim', 'HACİM STABİL'),
            "momentum": momentum_result['momentum'],
            "support_resistance": support_resistance,
            "bollinger_status": bollinger['status'],
            "atr_label": atr_result['label'],
            "whale_spike": whale_spike,
            "rsi_multi": rsi_multi,
            "volatility": ai_rsi_trend.get('volatilite', 'STABİL'),
            "sentiment": sentiment,
            "wick_filter": wick_filter,
            "fear_greed": fear_greed_status,
            "pump_dump": pump_dump_result['pump_dump']
        }
        
        # Calculate scores
        decision_result = calculate_scores(analysis, self.config.decision)
        code_decision = decision_result['action']
        
        # Get GPT decision
        gpt_result = self.ai.get_final_decision(analysis)
        gpt_decision = gpt_result['decision']
        
        # Validate consensus
        final_action = validate_decision(code_decision, gpt_decision)
        
        # Ensure we don't trade if time isn't suitable, even if AI says yes
        if not time_result['suitable']:
            logger.warning("Market time filter active. Action overridden to BEKLE.")
            final_action = "BEKLE"
            
        logger.info(f"📊 Long Score: {decision_result['long_score']}")
        logger.info(f"📊 Short Score: {decision_result['short_score']}")
        logger.info(f"💻 Code Decision: {code_decision}")
        logger.info(f"🤖 GPT Decision: {gpt_decision}")
        logger.info(f"✅ FINAL ACTION: {final_action}")
        
        # ===== PHASE 6: TP/SL CALCULATION =====
        tp_sl_ratios = {"tp_percent": 1.0, "sl_percent": 1.0}
        
        if final_action in ["LONG", "SHORT"]:
            logger.info("💰 Phase 6: TP/SL Calculation")
            tp_sl_ratios = self.ai.calculate_tp_sl_ratios({
                "trend": analysis['trend'],
                "rsi": rsi_label,
                "macd": macd_status,
                "support_resistance": support_resistance,
                "volume": analysis['volume'],
                "volatility": analysis['volatility']
            })
            logger.info(f"TP: {tp_sl_ratios['tp_percent']}%, SL: {tp_sl_ratios['sl_percent']}%")
        
        return {
            "final_action": final_action,
            "entry_price": entry_price,
            "tp_percent": tp_sl_ratios['tp_percent'],
            "sl_percent": tp_sl_ratios['sl_percent'],
            "long_score": decision_result['long_score'],
            "short_score": decision_result['short_score'],
            "analysis": analysis,
            "indicators": {
                "rsi": rsi,
                "macd": macd_result,
                "bollinger": bollinger,
                "atr": atr_result
            }
        }
    
    def execute_trade_if_needed(self, analysis_result: Dict[str, Any]) -> bool:
        """Execute trade using Alpaca with Inverse ETF Cash Account logic"""
        action = analysis_result['final_action']
        
        if action == "BEKLE":
            logger.info("⏸️ No trade action - BEKLE")
            return False
        
        if not self.config.enable_live_trading:
            logger.warning("⚠️ LIVE TRADING DISABLED - Simulating only")
            logger.info(f"Would execute: {action} at roughly ${analysis_result['entry_price']}")
            return False
            
        # IMPORTANT: Inverse ETF Cash Account Logic
        # We always buy. If LONG, buy target symbol. If SHORT, buy inverse symbol.
        target_symbol = self.config.symbol
        execution_price = analysis_result['entry_price']
        
        if action == "SHORT":
            target_symbol = self.config.inverse_symbol
            logger.info(f"🔄 SHORT Signal -> Flipping target to Inverse ETF: {target_symbol}")
            # We need the current price of the inverse ETF to execute correctly
            inv_quote = self.fetcher.fetch_latest_quote(target_symbol)
            if not inv_quote:
                 logger.error(f"❌ Failed to get price for inverse ETF {target_symbol}. Aborting trade.")
                 return False
            execution_price = inv_quote['ask_price']
            logger.info(f"Current {target_symbol} Price: ${execution_price}")
        
        logger.info(f"🎯 Executing Bracket BUY on {target_symbol}...")
        
        trade_result = self.trading_client.execute_trade(
            action="LONG", # We are always LONGING the asset (either normal or inverse) 
            entry_price=execution_price,
            usd_amount=self.config.trade_amount_usd,
            tp_percent=analysis_result['tp_percent'],
            sl_percent=analysis_result['sl_percent'],
            symbol=target_symbol
        )
        
        if trade_result['success']:
            logger.info("✅ Bracket trade set successfully on Alpaca!")
            
            # Prepare trade data for logging
            trade_data = {
                "action": f"{action} ({target_symbol})",
                "entry_price": trade_result['entry_price'],
                "tp_percent": analysis_result['tp_percent'],
                "sl_percent": analysis_result['sl_percent'],
                "tp_price": trade_result['tp_price'],
                "sl_price": trade_result['sl_price'],
                "order_id": trade_result['order_id']
            }
            
            # Send Telegram notification
            message = self.telegram.format_trade_message(trade_data)
            self.telegram.send_message(message)
            
            # Log to Google Sheets
            self.sheets.log_trade(trade_data)
            
            return True
        else:
            logger.error(f"❌ Trade execution failed: {trade_result.get('error', 'Unknown')}")
            return False
