"""
Market order implementation for Binance USDT-M Futures.
"""
import sys
import os
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.binance_client import BinanceFuturesClient
from src.config import Config
from src.utils import (
    validate_symbol, validate_quantity, validate_side,
    log_order_placement, log_order_success, log_order_error,
    logger
)


def place_market_order(symbol: str, side: str, quantity: str, 
                      position_side: str = "BOTH") -> Optional[dict]:
    """
    Place a market order on Binance Futures.
    
    Args:
        symbol: Trading symbol (e.g., 'BTCUSDT')
        side: Order side ('BUY' or 'SELL')
        quantity: Order quantity
        position_side: Position side ('BOTH', 'LONG', 'SHORT')
        
    Returns:
        Order response dictionary or None if failed
    """
    # Validate inputs
    if not validate_symbol(symbol):
        return None
    
    side_valid = validate_side(side)
    if not side_valid:
        return None
    
    qty = validate_quantity(quantity)
    if qty is None:
        return None
    
    # Log order placement attempt
    log_order_placement("MARKET", symbol, side_valid, quantity=str(qty), position_side=position_side)
    
    try:
        # Initialize client
        client = BinanceFuturesClient()
        
        # Place order
        response = client.place_market_order(
            symbol=symbol.upper(),
            side=side_valid,
            quantity=str(qty),
            position_side=position_side
        )
        
        # Log success
        order_id = response.get('orderId')
        log_order_success(order_id, "MARKET", symbol)
        logger.info(f"Market order details: {response}")
        
        return response
    
    except Exception as e:
        log_order_error(str(e), "MARKET", symbol)
        return None


def main():
    """CLI entry point for market orders."""
    if len(sys.argv) < 4:
        print("Usage: python market_orders.py <SYMBOL> <SIDE> <QUANTITY> [POSITION_SIDE]")
        print("Example: python market_orders.py BTCUSDT BUY 0.01")
        print("Example: python market_orders.py BTCUSDT SELL 0.01 LONG")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = sys.argv[3]
    position_side = sys.argv[4] if len(sys.argv) > 4 else "BOTH"
    
    result = place_market_order(symbol, side, quantity, position_side)
    
    if result:
        print(f"✓ Market order placed successfully!")
        print(f"  Order ID: {result.get('orderId')}")
        print(f"  Symbol: {result.get('symbol')}")
        print(f"  Side: {result.get('side')}")
        print(f"  Quantity: {result.get('origQty')}")
        print(f"  Status: {result.get('status')}")
    else:
        print("✗ Failed to place market order. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()

