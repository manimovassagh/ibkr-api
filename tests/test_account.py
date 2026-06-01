from unittest.mock import patch
import pytest
from ibkr.client import IBKRClient
from ibkr.account import get_account_summary, get_positions

_TAGS = "NetLiquidation,TotalCashValue,UnrealizedPnL,RealizedPnL,EquityWithLoanValue"


def test_get_account_summary_calls_req_and_returns_data():
    client = IBKRClient()
    with patch.object(client, "reqAccountSummary") as mock_req, \
         patch.object(client, "cancelAccountSummary"):
        def fake_req(*args):
            # simulate callbacks arriving after the request
            client._account_summary["NetLiquidation"] = {"value": "100000.00", "currency": "USD"}
            client._account_summary["TotalCashValue"] = {"value": "50000.00", "currency": "USD"}
            client._account_summary_done.set()
        mock_req.side_effect = fake_req
        result = get_account_summary(client, timeout=1.0)
    assert result["NetLiquidation"]["value"] == "100000.00"
    mock_req.assert_called_once_with(1, "All", _TAGS)


def test_get_account_summary_raises_on_timeout():
    client = IBKRClient()
    with patch.object(client, "reqAccountSummary"), patch.object(client, "cancelAccountSummary"):
        with pytest.raises(TimeoutError, match="Account summary"):
            get_account_summary(client, timeout=0.01)


def test_get_positions_returns_positions():
    client = IBKRClient()
    with patch.object(client, "reqPositions") as mock_req, \
         patch.object(client, "cancelPositions"):
        def fake_req():
            # simulate position callback arriving after the request
            client._positions.append(
                {"account": "DU123", "symbol": "AAPL", "secType": "STK", "pos": 10.0, "avgCost": 150.0}
            )
            client._positions_done.set()
        mock_req.side_effect = fake_req
        result = get_positions(client, timeout=1.0)
    assert len(result) == 1
    assert result[0]["symbol"] == "AAPL"


def test_get_positions_raises_on_timeout():
    client = IBKRClient()
    with patch.object(client, "reqPositions"), patch.object(client, "cancelPositions"):
        with pytest.raises(TimeoutError, match="Positions"):
            get_positions(client, timeout=0.01)
