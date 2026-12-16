import http.cookiejar
import os
import sys

import aiohttp
from aiohttp import CookieJar
from aiohttp.cookiejar import CookieJar as Jar


def restore_module(jar_path=None):
    path = sys.argv[1]
    jar = aiohttp.CookieJar()
    jar.load(path)
    return jar


def restore_imported():
    path = sys.argv[1]
    jar = CookieJar(unsafe=True)
    jar.load(path)
    return jar


def restore_environment():
    path = os.environ["COOKIE_FILE"]
    jar = aiohttp.CookieJar()
    jar.load(path)
    return jar


def restore_submodule():
    path = sys.argv[1]
    jar = Jar(quote_cookie=False)
    jar.load(path)
    return jar


def restore_keyword():
    path = sys.argv[1]
    jar = aiohttp.CookieJar()
    jar.load(file_path=path)
    return jar


def restore_fixed_path():
    jar = aiohttp.CookieJar()
    jar.load("/etc/app/cookies.pickle")
    return jar


def save_to_argument(jar):
    path = sys.argv[2]
    jar.save(path)


def restore_mozilla():
    path = sys.argv[1]
    jar = http.cookiejar.MozillaCookieJar()
    jar.load(path)
    return jar
