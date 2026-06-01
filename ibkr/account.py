from ibkr.client import IBKRClient

_SUMMARY_TAGS = "NetLiquidation,TotalCashValue,UnrealizedPnL,RealizedPnL,EquityWithLoanValue"
_REQ_ID = 1


def get_account_summary(client: IBKRClient, timeout: float = 10.0) -> dict:
    client._account_summary.clear()
    client._account_summary_done.clear()
    client.reqAccountSummary(_REQ_ID, "All", _SUMMARY_TAGS)
    if not client._account_summary_done.wait(timeout):
        raise TimeoutError("Account summary timed out — check IB Gateway connection")
    client.cancelAccountSummary(_REQ_ID)
    return dict(client._account_summary)


def get_positions(client: IBKRClient, timeout: float = 10.0) -> list:
    client._positions.clear()
    client._positions_done.clear()
    client.reqPositions()
    if not client._positions_done.wait(timeout):
        raise TimeoutError("Positions timed out — check IB Gateway connection")
    client.cancelPositions()
    return list(client._positions)
