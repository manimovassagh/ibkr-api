from unittest.mock import patch
import pytest
from ibapi.contract import Contract
from ibkr.client import IBKRClient
from ibkr.market_data import get_snapshot, get_historical_bars


def _aapl() -> Contract:
    c = Contract()
    c.symbol = "AAPL"
    c.secType = "STK"
    c.exchange = "SMART"
    c.currency = "USD"
    return c


def test_get_snapshot_returns_bid_ask_last():
    client = IBKRClient()
    with patch.object(client, "reqMktData") as mock_req, \
         patch.object(client, "cancelMktData"):
        def fake_req(rid, *args):
            # simulate tickPrice + tickSnapshotEnd callbacks firing on the event get_snapshot set up
            client._snapshots[rid] = {"bid": 150.0, "ask": 150.05, "last": 150.02}
            client._snapshot_done[rid].set()
        mock_req.side_effect = fake_req
        result = get_snapshot(client, _aapl(), req_id=100, timeout=1.0)
    assert result["bid"] == 150.0
    assert result["ask"] == 150.05
    assert result["last"] == 150.02


def test_get_snapshot_raises_on_timeout():
    client = IBKRClient()
    with patch.object(client, "reqMktData"), patch.object(client, "cancelMktData"):
        with pytest.raises(TimeoutError, match="Snapshot"):
            get_snapshot(client, _aapl(), req_id=101, timeout=0.01)


def test_get_historical_bars_returns_bars():
    client = IBKRClient()
    with patch.object(client, "reqHistoricalData") as mock_req:
        def fake_req(rid, *args):
            # simulate historicalData + historicalDataEnd callbacks firing
            client._historical_bars[rid].append(
                {"date": "20240101", "open": 180.0, "high": 182.0,
                 "low": 179.0, "close": 181.0, "volume": 1000000}
            )
            client._historical_done[rid].set()
        mock_req.side_effect = fake_req
        result = get_historical_bars(client, _aapl(), req_id=200, timeout=1.0)
    assert len(result) == 1
    assert result[0]["close"] == 181.0


def test_get_historical_bars_raises_on_timeout():
    client = IBKRClient()
    with patch.object(client, "reqHistoricalData"):
        with pytest.raises(TimeoutError, match="Historical"):
            get_historical_bars(client, _aapl(), req_id=201, timeout=0.01)
