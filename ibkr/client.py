import sys
import threading

from ibapi.client import EClient
from ibapi.wrapper import EWrapper

# IBKR sends these codes as normal connection-status messages, not errors
_SILENT_CODES = {2100, 2104, 2106, 2107, 2108, 2119, 2158}


class IBKRError(Exception):
    def __init__(self, req_id: int, code: int, message: str):
        super().__init__(f"[{code}] {message} (reqId={req_id})")
        self.req_id = req_id
        self.code = code


class IBKRClient(EWrapper, EClient):
    def __init__(self):
        EWrapper.__init__(self)
        EClient.__init__(self, wrapper=self)
        self._ready = threading.Event()
        self.next_order_id: int = 0

        # account data — written by callbacks, read by account.py
        self._account_summary: dict = {}
        self._account_summary_done = threading.Event()
        self._positions: list = []
        self._positions_done = threading.Event()

        # market data — keyed by req_id so concurrent requests don't collide
        self._historical_bars: dict[int, list] = {}
        self._historical_done: dict[int, threading.Event] = {}
        self._snapshots: dict[int, dict] = {}
        self._snapshot_done: dict[int, threading.Event] = {}

    def connect_and_run(self, host: str, port: int, client_id: int, timeout: float = 10.0) -> None:
        self.connect(host, port, client_id)
        t = threading.Thread(target=self.run, daemon=True)
        t.start()
        if not self._ready.wait(timeout=timeout):
            raise ConnectionError(
                f"Timed out waiting for IB Gateway on {host}:{port} — is it running and logged in?"
            )

    # --- EWrapper: connection ---

    def nextValidId(self, orderId: int) -> None:
        self.next_order_id = orderId
        self._ready.set()

    def error(self, reqId: int, errorCode: int, errorString: str, advancedOrderRejectJson: str = "") -> None:
        if errorCode in _SILENT_CODES:
            return
        prefix = "[IBKR info]" if errorCode < 1000 else "[IBKR error]"
        print(f"{prefix} reqId={reqId} ({errorCode}) {errorString}", file=sys.stderr)

    # --- EWrapper: account ---

    def accountSummary(self, reqId: int, account: str, tag: str, value: str, currency: str) -> None:
        self._account_summary[tag] = {"value": value, "currency": currency}

    def accountSummaryEnd(self, reqId: int) -> None:
        self._account_summary_done.set()

    def position(self, account: str, contract, pos: float, avgCost: float) -> None:
        self._positions.append({
            "account": account,
            "symbol": contract.symbol,
            "secType": contract.secType,
            "pos": pos,
            "avgCost": avgCost,
        })

    def positionEnd(self) -> None:
        self._positions_done.set()

    # --- EWrapper: historical data ---

    def historicalData(self, reqId: int, bar) -> None:
        if reqId not in self._historical_bars:
            self._historical_bars[reqId] = []
        self._historical_bars[reqId].append({
            "date": bar.date, "open": bar.open, "high": bar.high,
            "low": bar.low, "close": bar.close, "volume": bar.volume,
        })

    def historicalDataEnd(self, reqId: int, start: str, end: str) -> None:
        if reqId in self._historical_done:
            self._historical_done[reqId].set()

    # --- EWrapper: snapshot quotes ---

    def tickPrice(self, reqId: int, tickType: int, price: float, attrib) -> None:
        if reqId not in self._snapshots:
            self._snapshots[reqId] = {}
        label = {1: "bid", 2: "ask", 4: "last"}.get(tickType)
        if label:
            self._snapshots[reqId][label] = price

    def tickSnapshotEnd(self, reqId: int) -> None:
        if reqId in self._snapshot_done:
            self._snapshot_done[reqId].set()
