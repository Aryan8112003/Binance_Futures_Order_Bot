"""
Stop-Limit order implementation for Binance USDT-M Futures.
A stop-limit order triggers a limit order when the stop price is reached.
"""
import sys
import os
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.binance_client import BinanceFuturesClient
from src.utils import (
    validate_symbol, validate_quantity, validate_price, validate_side,
    validate_time_in_force, log_order_placement, log_order_success,
    log_order_error, logger
)


def place_stop_limit_order(symbol: str, side: str, quantity: str, price: str,
                           stop_price: str, time_in_force: str = "GTC",
                           position_side: str = "BOTH") -> Optional[dict]:
    """
    Place a stop-limit order on Binance Futures.
    
    When the stop price is reached, a limit order is triggered at the specified price.
    
    Args:
        symbol: Trading symbol (e.g., 'BTCUSDT')
        side: Order side ('BUY' or 'SELL')
        quantity: Order quantity
        price: Limit price (execution price)
        stop_price: Stop price (trigger price)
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
    
    stop_price_valid = validate_price(stop_price)
    if stop_price_valid is None:
        return None
    
    tif_valid = validate_time_in_force(time_in_force)
    if not tif_valid:
        return None
    
    # Validate stop price logic
    if side_valid == "BUY" and stop_price_valid <= price_valid:
        logger.error(f"For BUY stop-limit: stop_price ({stop_price_valid}) must be > limit_price ({price_valid})")
        return None
    elif side_valid == "SELL" and stop_price_valid >= price_valid:
        logger.error(f"For SELL stop-limit: stop_price ({stop_price_valid}) must be < limit_price ({price_valid})")
        return None
    
    # Log order placement attempt
    log_order_placement(
        "STOP-LIMIT", symbol, side_valid,
        quantity=str(qty), price=str(price_valid),
        stop_price=str(stop_price_valid), time_in_force=tif_valid,
        position_side=position_side
    )
    
    try:
        # Initialize client
        client = BinanceFuturesClient()
        
        # Place order
        response = client.place_stop_limit_order(
            symbol=symbol.upper(),
            side=side_valid,
            quantity=str(qty),
            price=str(price_valid),
            stop_price=str(stop_price_valid),
            time_in_force=tif_valid,
            position_side=position_side
        )
        
        # Log success
        order_id = response.get('orderId')
        log_order_success(order_id, "STOP-LIMIT", symbol)
        logger.info(f"Stop-limit order details: {response}")
        
        return response
    
    except Exception as e:
        log_order_error(str(e), "STOP-LIMIT", symbol)
        return None


def main():
    """CLI entry point for stop-limit orders."""
    if len(sys.argv) < 6:
        print("Usage: python stop_limit.py <SYMBOL> <SIDE> <QUANTITY> <PRICE> <STOP_PRICE> [TIME_IN_FORCE] [POSITION_SIDE]")
        print("Example: python stop_limit.py BTCUSDT BUY 0.01 50000 49500")
        print("  (Buy when price drops to 49500, execute limit order at 50000)")
        print("Example: python stop_limit.py BTCUSDT SELL 0.01 51000 51500")
        print("  (Sell when price rises to 51500, execute limit order at 51000)")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = sys.argv[3]
    price = sys.argv[4]
    stop_price = sys.argv[5]
    time_in_force = sys.argv[6] if len(sys.argv) > 6 else "GTC"
    position_side = sys.argv[7] if len(sys.argv) > 7 else "BOTH"
    
    result = place_stop_limit_order(symbol, side, quantity, price, stop_price, time_in_force, position_side)
    
    if result:
        print(f"✓ Stop-limit order placed successfully!")
        print(f"  Order ID: {result.get('orderId')}")
        print(f"  Symbol: {result.get('symbol')}")
        print(f"  Side: {result.get('side')}")
        print(f"  Quantity: {result.get('origQty')}")
        print(f"  Limit Price: {result.get('price')}")
        print(f"  Stop Price: {result.get('stopPrice')}")
        print(f"  Status: {result.get('status')}")
    else:
        print("✗ Failed to place stop-limit order. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()

