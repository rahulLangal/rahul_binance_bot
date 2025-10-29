import os
import sys
import argparse
import bitmex
import json

# Add project root to path to allow for module imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from logger import log
try:
    from config import BITMEX_API_KEY, BITMEX_API_SECRET
except ImportError:
    log.error("Error: config.py not found or keys are missing.")
    sys.exit(1)

def place_limit_order(symbol, side, quantity, price):
    """Places a limit order on BitMEX Testnet."""
    if not all([BITMEX_API_KEY, BITMEX_API_SECRET]) or BITMEX_API_KEY == "YOUR_BITMEX_API_KEY":
        msg = "API Key or Secret not configured in src/config.py."
        log.error(msg)
        return {"error": msg}

    try:
        client = bitmex.bitmex(test=True, api_key=BITMEX_API_KEY, api_secret=BITMEX_API_SECRET)
        log.info(f"Attempting to place LIMIT {side} order for {quantity} {symbol} at {price}...")

        # Get instrument details to validate price
        instrument_data = client.Instrument.Instrument_get(filter=json.dumps({"symbol": symbol})).result()
        if not instrument_data or not instrument_data[0]:
            msg = f"Could not retrieve instrument details for {symbol}."
            log.error(msg)
            return {"error": msg}
        
        instrument = instrument_data[0][0]
        tick_size = instrument.get('tickSize')
        min_price = instrument.get('minPrice')

        if tick_size is None or min_price is None:
            msg = f"Could not retrieve tickSize or minPrice for {symbol}."
            log.error(msg)
            return {"error": msg}

        # Validate price
        if price < min_price:
            msg = f"Limit price {price} is below the minimum price {min_price} for {symbol}."
            log.error(msg)
            return {"error": msg}
        
        if (price / tick_size) % 1 != 0:
            msg = f"Limit price {price} is not a valid tick size multiple of {tick_size} for {symbol}."
            log.error(msg)
            return {"error": msg}

        order = client.Order.Order_new(
            symbol=symbol,
            side=side,
            orderQty=quantity,
            ordType='Limit',
            price=price
        ).result()

        log.info(f"Successfully placed order: {order}")
        print(f"Success! Order ID: {order[0]['orderID']}")
        print(order[0])
        return order[0]
    except Exception as e:
        log.error(f"API Error placing limit order for {symbol}: {e}")
        print(f"API Error: {e}")
        return {"error": str(e)}

def validate_args(args):
    """Validate command-line arguments."""
    # BitMEX symbols don't necessarily end with USDT
    # if not args.symbol.endswith("USDT"):
    #     log.warning(f"Symbol '{args.symbol}' might not be a USDT-M futures pair.")

    if args.side.capitalize() not in ["Buy", "Sell"]:
        log.error(f"Invalid side: {args.side}. Must be 'Buy' or 'Sell'.")
        print("ERROR: Invalid side. Must be 'Buy' or 'Sell'.")
        sys.exit(1)

    if args.quantity <= 0:
        log.error(f"Invalid quantity: {args.quantity}. Must be a positive number.")
        print("ERROR: Invalid quantity. Must be a positive number.")
        sys.exit(1)

    if args.price <= 0:
        log.error(f"Invalid price: {args.price}. Must be a positive number.")
        print("ERROR: Invalid price. Must be a positive number.")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a limit order on BitMEX Testnet.")
    parser.add_argument("symbol", type=str, help="The trading symbol (e.g., XBTUSD)")
    parser.add_argument("side", type=str, choices=['Buy', 'Sell'], help="The order side (Buy or Sell)")
    parser.add_argument("quantity", type=int, help="The order quantity in contracts")
    parser.add_argument("price", type=float, help="The price for the limit order")

    if len(sys.argv) == 1:
        parser.print_help(sys.stderr)
        sys.exit(1)

    args = parser.parse_args()
    validate_args(args)

    place_limit_order(args.symbol.upper(), args.side.capitalize(), args.quantity, args.price)
