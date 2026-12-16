import os
import re


def checked_match(text):
    m = re.match(r"(\w+)", text)
    return m.group(1) if m else None


def home_with_default():
    return os.environ.get("HOME", "/").rstrip("/")


def user_with_keyword_default():
    return os.getenv("USER", default="nobody").lower()


def http_get(session, url):
    return session.get(url).json()


def required_home():
    return os.environ["HOME"].rstrip("/")


def match_or_fallback(text):
    return (re.match(r"(\w+)", text) or re.match("", "")).group(0)


def dict_lookup(record):
    return record.get("id").strip()


def port_with_default():
    return int(os.getenv("PORT", "8080"))


def handled_miss(text):
    try:
        return re.search(r"(\d+)", text).group(1)
    except AttributeError:
        return None


def broad_handler():
    try:
        return os.environ.get("HOME").rstrip("/")
    except Exception:
        return "/"


def bare_handler(text):
    try:
        return re.match(r"\d+", text).group(0)
    except:  # noqa: E722
        return ""


def path_match(path):
    return path.match("*.py")


def env_text():
    return str(os.getenv("MODE"))


def try_call(*funcs):
    for func in funcs:
        try:
            return func()
        except (AttributeError, TypeError):
            continue
    return None


def deferred_match(text):
    return try_call(lambda: re.match(r"(\w+)", text).group(1))


def settings_lookup(config):
    return config.getenv("PORT").strip()


def multiline_handler(text):
    try:
        return re.search(r"(\d+)", text).group(1)
    except (
        AttributeError,
        IndexError,
    ):
        return None
