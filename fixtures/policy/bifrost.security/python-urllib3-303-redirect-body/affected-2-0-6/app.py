import json

import urllib3
from urllib3 import PoolManager as Manager

TOKEN_BODY = json.dumps({"token": "secret"}).encode()


def post_body(url):
    http = urllib3.PoolManager()
    return http.request("POST", url, body=TOKEN_BODY, headers={"Content-Type": "application/json"})


def post_fields(url, password):
    http = Manager()
    return http.request("POST", url, fields={"user": "svc", "password": password})


def put_positional(url, form):
    http = urllib3.PoolManager()
    return http.request("PUT", url, form)


def urlopen_body(url):
    http = urllib3.PoolManager()
    return http.urlopen("POST", url, body=TOKEN_BODY)


def pool_positional_body():
    pool = urllib3.HTTPConnectionPool("api.internal")
    return pool.urlopen("POST", "/login", TOKEN_BODY)


def proxy_body(url):
    proxy = urllib3.ProxyManager("http://proxy.internal:3128")
    return proxy.request("POST", url, body=TOKEN_BODY, retries=3)


def get_fields(url):
    http = urllib3.PoolManager()
    return http.request("GET", url, fields={"q": "search"})


def no_body(url):
    http = urllib3.PoolManager()
    return http.request("POST", url)


def none_body(url):
    http = urllib3.PoolManager()
    return http.request("POST", url, body=None)


def redirects_off(url):
    http = urllib3.PoolManager()
    return http.request("POST", url, body=TOKEN_BODY, redirect=False)


def retries_off(url):
    http = urllib3.PoolManager()
    return http.request("POST", url, body=TOKEN_BODY, retries=False)


def urlopen_positional_redirect(url):
    http = urllib3.PoolManager()
    return http.urlopen("POST", url, False, body=TOKEN_BODY)


def pool_positional_redirect():
    pool = urllib3.HTTPConnectionPool("api.internal")
    return pool.urlopen("POST", "/login", TOKEN_BODY, None, None, False)


def get_positional_body(url):
    http = urllib3.PoolManager()
    return http.request("GET", url, TOKEN_BODY)


def method_keyword_fields(url, password):
    http = urllib3.PoolManager()
    return http.request(method="POST", url=url, fields={"password": password})


def pool_positional_retries_off():
    pool = urllib3.HTTPConnectionPool("api.internal")
    return pool.urlopen("POST", "/login", TOKEN_BODY, {}, False)


def https_pool_body():
    pool = urllib3.HTTPSConnectionPool("api.internal")
    return pool.urlopen("POST", "/login", body=TOKEN_BODY, assert_same_host=False)
