"""
OCO (One-Cancels-the-Other) order implementation for Binance USDT-M Futures.
Places a take-profit limit order and a stop-loss order simultaneously.
When one executes, the other is automatically cancelled.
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


def place_oco_order(symbol: str, side: str, quantity: str, price: str,
                   stop_price: str, stop_limit_price: str,
                   stop_limit_time_in_force: str = "GTC",
                   position_side: str = "BOTH") -> Optional[dict]:
    """
    Place an OCO (One-Cancels-the-Other) order on Binance Futures.
    
    Creates two orders:
    1. Limit order at 'price' (take profit)
    2. Stop-limit order at 'stop_limit_price' triggered by 'stop_price' (stop loss)
    
    When one executes, the other is automatically cancelled.
    
    Args:
        symbol: Trading symbol (e.g., 'BTCUSDT')
        side: Order side ('BUY' or 'SELL')
        quantity: Order quantity
        price: Limit price (take profit)
        stop_price: Stop price (trigger for stop loss)
        stop_limit_price: Stop limit price (execution price for stop loss)
        stop_limit_time_in_force: Time in force for stop limit order
        position_side: Position side ('BOTH', 'LONG', 'SHORT')
        
    Returns:
        OCO order response dictionary or None if failed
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
    
    stop_limit_price_valid = validate_price(stop_limit_price)
    if stop_limit_price_valid is None:
        return None
    
    tif_valid = validate_time_in_force(stop_limit_time_in_force)
    if not tif_valid:
        return None
    
    # Validate OCO order logic
    if side_valid == "BUY":
        # For BUY: take profit should be above current price, stop loss below
        # stop_price should trigger when price drops, stop_limit_price should be below stop_price
        if stop_price_valid >= stop_limit_price_valid:
            logger.error(f"For BUY OCO: stop_price ({stop_price_valid}) should be < stop_limit_price ({stop_limit_price_valid})")
            return None
    else:  # SELL
        # For SELL: take profit should be below current price, stop loss above
        # stop_price should trigger when price rises, stop_limit_price should be above stop_price
        if stop_price_valid <= stop_limit_price_valid:
            logger.error(f"For SELL OCO: stop_price ({stop_price_valid}) should be > stop_limit_price ({stop_limit_price_valid})")
            return None
    
    # Log order placement attempt
    log_order_placement(
        "OCO", symbol, side_valid,
        quantity=str(qty), price=str(price_valid),
        stop_price=str(stop_price_valid),
        stop_limit_price=str(stop_limit_price_valid),
        stop_limit_time_in_force=tif_valid,
        position_side=position_side
    )
    
    try:
        # Initialize client
        client = BinanceFuturesClient()
        
        # Place OCO order
        response = client.place_oco_order(
            symbol=symbol.upper(),
            side=side_valid,
            quantity=str(qty),
            price=str(price_valid),
            stop_price=str(stop_price_valid),
            stop_limit_price=str(stop_limit_price_valid),
            stop_limit_time_in_force=tif_valid,
            position_side=position_side
        )
        
        # Log success
        order_list_id = response.get('orderListId')
        log_order_success(order_list_id, "OCO", symbol)
        logger.info(f"OCO order details: {response}")
        
        return response
    
    except Exception as e:
        log_order_error(str(e), "OCO", symbol)
        return None


def main():
    """CLI entry point for OCO orders."""
    if len(sys.argv) < 7:
        print("Usage: python oco.py <SYMBOL> <SIDE> <QUANTITY> <PRICE> <STOP_PRICE> <STOP_LIMIT_PRICE> [STOP_LIMIT_TIF] [POSITION_SIDE]")
        print("Example: python oco.py BTCUSDT BUY 0.01 52000 48000 47500")
        print("  (Take profit at 52000, stop loss triggered at 48000, executed at 47500)")
        print("Example: python oco.py BTCUSDT SELL 0.01 48000 52000 52500")
        print("  (Take profit at 48000, stop loss triggered at 52000, executed at 52500)")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = sys.argv[3]
    price = sys.argv[4]
    stop_price = sys.argv[5]
    stop_limit_price = sys.argv[6]
    stop_limit_time_in_force = sys.argv[7] if len(sys.argv) > 7 else "GTC"
    position_side = sys.argv[8] if len(sys.argv) > 8 else "BOTH"
    
    result = place_oco_order(
        symbol, side, quantity, price, stop_price,
        stop_limit_price, stop_limit_time_in_force, position_side
    )
    
    if result:
        print(f"✓ OCO order placed successfully!")
        print(f"  Order List ID: {result.get('orderListId')}")
        print(f"  Symbol: {result.get('symbol')}")
        print(f"  Side: {result.get('side')}")
        print(f"  Quantity: {result.get('quantity')}")
        print(f"  Limit Price (TP): {price}")
        print(f"  Stop Price: {stop_price}")
        print(f"  Stop Limit Price (SL): {stop_limit_price}")
        print(f"  Status: {result.get('listStatusType')}")
        
        # Show individual orders
        orders = result.get('orders', [])
        if orders:
            print(f"\n  Individual Orders:")
            for i, order in enumerate(orders, 1):
                print(f"    Order {i}: ID={order.get('orderId')}, Type={order.get('type')}")
    else:
        print("✗ Failed to place OCO order. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()

