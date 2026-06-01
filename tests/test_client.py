import threading
from unittest.mock import patch
import pytest
from ibkr.client import IBKRClient, IBKRError


def test_nextvalidid_sets_ready_and_stores_order_id():
    client = IBKRClient()
    assert not client._ready.is_set()
    client.nextValidId(42)
    assert client._ready.is_set()
    assert client.next_order_id == 42


def test_error_silent_codes_produce_no_output(capsys):
    client = IBKRClient()
    client.error(-1, 2104, "Market data farm connection is OK")
    client.error(-1, 2106, "HMDS data farm connection is OK")
    captured = capsys.readouterr()
    assert captured.err == ""


def test_error_below_1000_prints_to_stderr(capsys):
    client = IBKRClient()
    client.error(1, 502, "Couldn't connect to TWS")
    captured = capsys.readouterr()
    assert "502" in captured.err
    assert "info" in captured.err


def test_error_above_1000_prints_as_error(capsys):
    client = IBKRClient()
    client.error(1, 1100, "Connectivity between IB and TWS has been lost")
    captured = capsys.readouterr()
    assert "1100" in captured.err
    assert "error" in captured.err


def test_connect_and_run_raises_on_timeout():
    client = IBKRClient()
    with patch.object(client, "connect"), patch.object(client, "run"):
        with pytest.raises(ConnectionError, match="Timed out"):
            client.connect_and_run("127.0.0.1", 4002, 1, timeout=0.01)
