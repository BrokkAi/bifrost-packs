import requests
from requests import get as fetch

PROXIES = {"https": "http://svc:hunter2@proxy.internal:3128"}


def module_get(url):
    return requests.get(url, proxies={"https": "http://svc:hunter2@proxy.internal:3128"})


def session_post(url, body):
    session = requests.Session()
    return session.post(
        url,
        data=body,
        proxies={"http": "http://proxy.internal:3128", "https": "http://svc:hunter2@proxy.internal:3128"},
        allow_redirects=True,
    )


def aliased(url):
    return fetch(url, proxies={"all": "socks5h://svc:hunter2@proxy.internal:1080"})


def host_key(url):
    return requests.request("GET", url, proxies={"https://api.example.com": "http://svc:pw@proxy.internal"})


def head_following(url):
    return requests.head(url, proxies={"https": "http://svc:pw@proxy.internal:3128"}, allow_redirects=True)


def no_credentials(url):
    return requests.get(url, proxies={"https": "http://proxy.internal:3128"})


def http_only(url):
    return requests.get(url, proxies={"http": "http://svc:hunter2@proxy.internal:3128"})


def redirects_off(url):
    return requests.get(url, proxies={"https": "http://svc:hunter2@proxy.internal:3128"}, allow_redirects=False)


def head_default(url):
    return requests.head(url, proxies={"https": "http://svc:pw@proxy.internal:3128"})


def from_variable(url):
    return requests.get(url, proxies=PROXIES)
