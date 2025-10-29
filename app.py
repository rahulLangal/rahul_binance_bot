import streamlit as st
import sys
import os

# Add the 'src' directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Now we can import the functions from our scripts
from market_orders import place_market_order
from advanced.stop_market_orders import place_stop_market_order
from advanced.stop_limit_orders import place_stop_limit_order

st.set_page_config(layout="wide")

st.title("BitMEX Trading Bot GUI")

st.sidebar.header("Order Parameters")

order_type = st.sidebar.selectbox(
    "Select Order Type",
    ["Market", "Stop Market", "Stop Limit"]
)

# --- Common Inputs ---
symbol = st.sidebar.text_input("Symbol", "XBTUSD").upper()
side = st.sidebar.selectbox("Side", ["Buy", "Sell"])
quantity = st.sidebar.number_input("Quantity (Contracts)", min_value=1, value=100)

# --- Conditional Inputs ---
price = None
stop_price = None

if order_type == "Stop Market":
    st.sidebar.subheader("Stop Market Parameters")
    stop_price = st.sidebar.number_input("Stop Price", min_value=0.01, format="%.2f")

elif order_type == "Stop Limit":
    st.sidebar.subheader("Stop Limit Parameters")
    stop_price = st.sidebar.number_input("Stop Price", min_value=0.01, format="%.2f")
    price = st.sidebar.number_input("Limit Price", min_value=0.01, format="%.2f")

# --- Execution Section ---
st.header(f"{order_type} Order Execution")

if st.button(f"Place {order_type} Order"):
    result = None
    with st.spinner("Placing order..."):
        if order_type == "Market":
            result = place_market_order(symbol, side, quantity)
        
        elif order_type == "Stop Market":
            if stop_price > 0:
                result = place_stop_market_order(symbol, side, quantity, stop_price)
            else:
                st.warning("Please enter a valid Stop Price.")

        elif order_type == "Stop Limit":
            if stop_price > 0 and price > 0:
                result = place_stop_limit_order(symbol, side, quantity, price, stop_price)
            else:
                st.warning("Please enter a valid Stop Price and Limit Price.")

    st.subheader("Order Result")
    if result:
        if result.get("error"):
            st.error(f"Error: {result['error']}")
        else:
            st.success("Order placed successfully!")
            st.json(result)
    else:
        st.info("Order not placed. Please check parameters.")
