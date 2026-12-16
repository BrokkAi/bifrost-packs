from os import getenv

environ = {"PORT": "8080"}


def port_text():
    return environ.get("PORT").strip()


def debug_flag():
    return getenv("DEBUG", "0")
