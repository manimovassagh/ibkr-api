import getpass
import keyring

_SERVICE = "ibkr_api"


def get_credentials() -> tuple[str, str]:
    username = keyring.get_password(_SERVICE, "username")
    password = keyring.get_password(_SERVICE, "password")
    if username is None or password is None:
        return _prompt_and_save()
    return username, password


def clear_credentials() -> None:
    keyring.delete_password(_SERVICE, "username")
    keyring.delete_password(_SERVICE, "password")


def _prompt_and_save() -> tuple[str, str]:
    print("IBKR credentials not found in Keychain. Enter them once — saved securely.")
    username = input("IBKR username: ").strip()
    password = getpass.getpass("IBKR password: ")
    keyring.set_password(_SERVICE, "username", username)
    keyring.set_password(_SERVICE, "password", password)
    return username, password
