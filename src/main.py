"""
Main Entry Point - BTC Trading Orchestrator MVP
Run this file to start the bot
"""
import logging
import schedule
import time
from orchestrator import TradingOrchestrator
from config import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def run_trading_cycle():
    """Run one complete trading cycle"""
    try:
        orchestrator = TradingOrchestrator()
        
        # Run analysis
        analysis_result = orchestrator.run_full_analysis()
        
        # Execute trade if needed
        orchestrator.execute_trade_if_needed(analysis_result)
        
        logger.info("Cycle completed successfully\n")
    except Exception as e:
        logger.error(f"Error in trading cycle: {e}", exc_info=True)


def main():
    """Main function - sets up scheduler and runs the bot"""
    logger.info("=" * 60)
    logger.info("🤖 BTC Trading Orchestrator MVP Starting...")
    logger.info("=" * 60)
    logger.info(f"Schedule: Every {config.schedule_interval_minutes} minutes")
    logger.info(f"Live Trading: {'ENABLED ⚠️' if config.enable_live_trading else 'DISABLED (Simulation)'}")
    logger.info(f"Trade Amount: ${config.trade_amount_usdt} USDT")
    logger.info(f"Symbol: {config.symbol}")
    logger.info("=" * 60)
    
    # Run immediately on startup
    logger.info("Running initial analysis...")
    run_trading_cycle()
    
    # Schedule subsequent runs
    schedule.every(config.schedule_interval_minutes).minutes.do(run_trading_cycle)
    
    logger.info(f"\n✅ Bot is now running. Next run in {config.schedule_interval_minutes} minutes...")
    logger.info("Press Ctrl+C to stop\n")
    
    # Keep running
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("\n👋 Bot stopped by user. Goodbye!")


if __name__ == "__main__":
    main()
