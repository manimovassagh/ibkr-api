import config
from ibkr.client import IBKRClient
from ibkr.account import get_account_summary, get_positions
from ibkr.market_data import get_snapshot, get_historical_bars
from ibapi.contract import Contract


def _aapl() -> Contract:
    c = Contract()
    c.symbol = "AAPL"
    c.secType = "STK"
    c.exchange = "SMART"
    c.currency = "USD"
    return c


def main():
    print("Connecting to IB Gateway...")
    client = IBKRClient()
    client.connect_and_run(config.HOST, config.PORT, config.CLIENT_ID)
    print(f"Connected. Next order ID: {client.next_order_id}\n")

    print("--- Account Summary ---")
    summary = get_account_summary(client)
    for tag, data in summary.items():
        print(f"  {tag}: {data['value']} {data['currency']}")

    print("\n--- Positions ---")
    positions = get_positions(client)
    if positions:
        for p in positions:
            print(f"  {p['symbol']} ({p['secType']}): {p['pos']} shares @ avg {p['avgCost']}")
    else:
        print("  (no open positions)")

    print("\n--- AAPL Snapshot Quote ---")
    try:
        quote = get_snapshot(client, _aapl())
        print(f"  bid={quote.get('bid')}  ask={quote.get('ask')}  last={quote.get('last')}")
    except TimeoutError as e:
        print(f"  {e}")

    print("\n--- AAPL Historical Bars (5D, 1 day) ---")
    try:
        bars = get_historical_bars(client, _aapl())
        for bar in bars:
            print(f"  {bar['date']}: O={bar['open']} H={bar['high']} L={bar['low']} C={bar['close']} V={bar['volume']}")
    except TimeoutError as e:
        print(f"  {e}")

    client.disconnect()
    print("\nDisconnected.")


if __name__ == "__main__":
    main()
