# Scanner fixture only (TP-US0744 plan section 4 item 1): never imported or run.
# test_read_only.py must report exactly these five forbidden forms.
import MetaTrader5 as mt5

s = "EURUSD"
mt5.order_send({"symbol": s})
mt5.initialize(login=123)
mt5.symbol_select(s, False)
mt5.symbol_select(s, enable=False)
mt5.symbol_select(s)
