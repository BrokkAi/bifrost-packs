"""Both calls repeat a network request, so network-call-in-loop reports each one."""
from urllib.request import urlopen


def fetch_all(urls, body):
    for url in urls:
        urlopen(url)
        urlopen(url, body, 5)
