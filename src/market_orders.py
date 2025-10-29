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

def place_market_order(symbol, side, quantity):
    """Places a market order on BitMEX Testnet and returns the result."""
    if not all([BITMEX_API_KEY, BITMEX_API_SECRET]) or BITMEX_API_KEY == "YOUR_BITMEX_API_KEY":
        msg = "API Key or Secret not configured in src/config.py."
        log.error(msg)
        return {"error": msg}

    try:
        client = bitmex.bitmex(test=True, api_key=BITMEX_API_KEY, api_secret=BITMEX_API_SECRET)
        log.info(f"Attempting to place BitMEX MARKET {side} order for {quantity} contracts of {symbol}...")

        # Get instrument details to validate symbol
        instrument_data = client.Instrument.Instrument_get(filter=json.dumps({"symbol": symbol})).result()
        if not instrument_data or not instrument_data[0]:
            msg = f"Could not retrieve instrument details for {symbol}. Invalid symbol?"
            log.error(msg)
            return {"error": msg}

        order = client.Order.Order_new(
            symbol=symbol,
            side=side,
            orderQty=quantity,
            ordType='Market'
        ).result()

        log.info(f"Successfully placed order: {order}")
        return order[0] # result() returns a tuple, we want the first element
    except Exception as e:
        log.error(f"API Error placing market order for {symbol}: {e}")
        # Return the error message for the GUI
        return {"error": str(e)}

# --- CLI Section ---
def validate_args(args):
    """Validate command-line arguments."""
    if args.side.capitalize() not in ["Buy", "Sell"]:
        sys.exit("ERROR: Invalid side. Must be 'Buy' or 'Sell'.")
    if args.quantity <= 0:
        sys.exit("ERROR: Invalid quantity. Must be a positive number.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a market order on the BitMEX Testnet.")
    parser.add_argument("symbol", type=str, help="The trading symbol (e.g., XBTUSD for Bitcoin)")
    parser.add_argument("side", type=str, choices=['Buy', 'Sell'], help="The order side (Buy or Sell)")
    parser.add_argument("quantity", type=int, help="The order quantity in contracts (e.g., 100 for $100 worth)")

    args = parser.parse_args()
    validate_args(args)

    result = place_market_order(args.symbol.upper(), args.side.capitalize(), args.quantity)
    print(result)
