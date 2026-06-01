import threading

from ibapi.contract import Contract

from ibkr.client import IBKRClient


def get_snapshot(client: IBKRClient, contract: Contract, req_id: int = 100, timeout: float = 10.0) -> dict:
    done = threading.Event()
    client._snapshots[req_id] = {}
    client._snapshot_done[req_id] = done
    client.reqMktData(req_id, contract, "", True, False, [])
    if not done.wait(timeout):
        raise TimeoutError(f"Snapshot timed out for {contract.symbol} — market may be closed")
    client.cancelMktData(req_id)
    return dict(client._snapshots[req_id])


def get_historical_bars(
    client: IBKRClient,
    contract: Contract,
    duration: str = "5 D",
    bar_size: str = "1 day",
    what_to_show: str = "TRADES",
    req_id: int = 200,
    timeout: float = 30.0,
) -> list:
    done = threading.Event()
    client._historical_bars[req_id] = []
    client._historical_done[req_id] = done
    client.reqHistoricalData(req_id, contract, "", duration, bar_size, what_to_show, 1, 1, False, [])
    if not done.wait(timeout):
        raise TimeoutError(f"Historical data timed out for {contract.symbol}")
    return list(client._historical_bars[req_id])
