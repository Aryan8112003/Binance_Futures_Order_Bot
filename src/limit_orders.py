"""
Limit order implementation for Binance USDT-M Futures.
"""
import sys
import os
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.binance_client import BinanceFuturesClient
from src.config import Config
from src.utils import (
    validate_symbol, validate_quantity, validate_price, validate_side,
    validate_time_in_force, log_order_placement, log_order_success,
    log_order_error, logger
)


def place_limit_order(symbol: str, side: str, quantity: str, price: str,
                     time_in_force: str = "GTC", position_side: str = "BOTH") -> Optional[dict]:
    """
    Place a limit order on Binance Futures.
    
    Args:
        symbol: Trading symbol (e.g., 'BTCUSDT')
        side: Order side ('BUY' or 'SELL')
        quantity: Order quantity
        price: Limit price
        time_in_force: Time in force ('GTC', 'IOC', 'FOK')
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
    
    price_valid = validate_price(price)
    if price_valid is None:
        return None
    
    tif_valid = validate_time_in_force(time_in_force)
    if not tif_valid:
        return None
    
    # Log order placement attempt
    log_order_placement(
        "LIMIT", symbol, side_valid,
        quantity=str(qty), price=str(price_valid),
        time_in_force=tif_valid, position_side=position_side
    )
    
    try:
        # Initialize client
        client = BinanceFuturesClient()
        
        # Place order
        response = client.place_limit_order(
            symbol=symbol.upper(),
            side=side_valid,
            quantity=str(qty),
            price=str(price_valid),
            time_in_force=tif_valid,
            position_side=position_side
        )
        
        # Log success
        order_id = response.get('orderId')
        log_order_success(order_id, "LIMIT", symbol)
        logger.info(f"Limit order details: {response}")
        
        return response
    
    except Exception as e:
        log_order_error(str(e), "LIMIT", symbol)
        return None


def main():
    """CLI entry point for limit orders."""
    if len(sys.argv) < 5:
        print("Usage: python limit_orders.py <SYMBOL> <SIDE> <QUANTITY> <PRICE> [TIME_IN_FORCE] [POSITION_SIDE]")
        print("Example: python limit_orders.py BTCUSDT BUY 0.01 50000")
        print("Example: python limit_orders.py BTCUSDT SELL 0.01 51000 IOC LONG")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = sys.argv[3]
    price = sys.argv[4]
    time_in_force = sys.argv[5] if len(sys.argv) > 5 else "GTC"
    position_side = sys.argv[6] if len(sys.argv) > 6 else "BOTH"
    
    result = place_limit_order(symbol, side, quantity, price, time_in_force, position_side)
    
    if result:
        print(f"✓ Limit order placed successfully!")
        print(f"  Order ID: {result.get('orderId')}")
        print(f"  Symbol: {result.get('symbol')}")
        print(f"  Side: {result.get('side')}")
        print(f"  Quantity: {result.get('origQty')}")
        print(f"  Price: {result.get('price')}")
        print(f"  Status: {result.get('status')}")
    else:
        print("✗ Failed to place limit order. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()

