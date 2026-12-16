import os
import re
from os import environ, getenv

VERSION = re.compile(r"v(\d+)")


def first_word(text):
    return re.match(r"(\w+)", text).group(1)


def version_parts(text):
    return VERSION.search(text).groups()


def home_dir():
    return os.environ.get("HOME").rstrip("/")


def user_name():
    return getenv("USER").lower()


def port():
    return int(os.getenv("PORT"))


def language():
    return environ.get("LANG").split(".")


def parse_with_other_handler(text):
    try:
        value = int(text)
    except ValueError:
        value = 0
    return re.match(r"(\w+)", text).group(1), value


def timeout():
    return float(os.environ.get("TIMEOUT"))


def word_span(text):
    return re.search(r"\w+", text).span()
