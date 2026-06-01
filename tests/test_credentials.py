from unittest.mock import patch
import pytest
from ibkr.credentials import get_credentials, clear_credentials


def test_get_credentials_reads_from_keychain():
    with patch("ibkr.credentials.keyring.get_password") as mock_get:
        mock_get.side_effect = lambda svc, key: {"username": "testuser", "password": "testpass"}[key]
        user, pw = get_credentials()
    assert user == "testuser"
    assert pw == "testpass"


def test_get_credentials_prompts_and_saves_when_missing():
    with patch("ibkr.credentials.keyring.get_password", return_value=None), \
         patch("ibkr.credentials.keyring.set_password") as mock_set, \
         patch("builtins.input", return_value="myuser"), \
         patch("ibkr.credentials.getpass.getpass", return_value="mypass"):
        user, pw = get_credentials()
    assert user == "myuser"
    assert pw == "mypass"
    mock_set.assert_any_call("ibkr_api", "username", "myuser")
    mock_set.assert_any_call("ibkr_api", "password", "mypass")


def test_clear_credentials_removes_both_keys():
    with patch("ibkr.credentials.keyring.delete_password") as mock_del:
        clear_credentials()
    mock_del.assert_any_call("ibkr_api", "username")
    mock_del.assert_any_call("ibkr_api", "password")
