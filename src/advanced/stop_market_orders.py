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

def place_stop_market_order(symbol, side, quantity, stop_price):
    """Places a stop-market order on BitMEX Testnet and returns the result."""
    if not all([BITMEX_API_KEY, BITMEX_API_SECRET]) or BITMEX_API_KEY == "YOUR_BITMEX_API_KEY":
        msg = "API Key or Secret not configured in src/config.py."
        log.error(msg)
        return {"error": msg}

    try:
        client = bitmex.bitmex(test=True, api_key=BITMEX_API_KEY, api_secret=BITMEX_API_SECRET)
        log.info(f"Attempting to place STOP-MARKET {side} order for {quantity} {symbol} with stop price {stop_price}...")

        # Get instrument details to validate stop_price
        instrument_data = client.Instrument.Instrument_get(filter=json.dumps({"symbol": symbol})).result()
        log.debug(f"Instrument data raw: {instrument_data}") # Added debug log

        if not instrument_data or not instrument_data[0]:
            msg = f"Could not retrieve instrument details for {symbol}."
            log.error(msg)
            return {"error": msg}
        
        instrument = instrument_data[0][0]
        log.debug(f"Instrument details: {instrument}") # Added debug log

        tick_size = instrument.get('tickSize')
        min_price = instrument.get('minPrice')

        if tick_size is None or min_price is None:
            msg = f"Could not retrieve tickSize or minPrice for {symbol}."
            log.error(msg)
            return {"error": msg}

        # Validate stop_price
        if stop_price < min_price:
            msg = f"Stop price {stop_price} is below the minimum price {min_price} for {symbol}."
            log.error(msg)
            return {"error": msg}
        
        if (stop_price / tick_size) % 1 != 0:
            msg = f"Stop price {stop_price} is not a valid tick size multiple of {tick_size} for {symbol}."
            log.error(msg)
            return {"error": msg}

        order = client.Order.Order_new(
            symbol=symbol,
            side=side,
            orderQty=quantity,
            ordType='Stop',
            stopPx=stop_price,
            execInst='LastPrice'
        ).result()

        log.info(f"Successfully placed order: {order}")
        return order[0]
    except Exception as e:
        log.error(f"API Error placing stop-market order: {e}")
        return {"error": str(e)}

# --- CLI Section ---
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a stop-market (stop-loss) order on the BitMEX Testnet.")
    parser.add_argument("symbol", type=str, help="The trading symbol (e.g., XBTUSD)")
    parser.add_argument("side", type=str, choices=['Buy', 'Sell'], help="The order side (Buy or Sell)")
    parser.add_argument("quantity", type=int, help="The order quantity in contracts")
    parser.add_argument("stop_price", type=float, help="The price at which the stop order will trigger")

    args = parser.parse_args()

    result = place_stop_market_order(args.symbol.upper(), args.side.capitalize(), args.quantity, args.stop_price)
    print(result)
