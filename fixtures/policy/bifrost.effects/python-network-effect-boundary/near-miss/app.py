"""No selected function reaches the network.

The same summary pack models these text helpers. They only read their
arguments, also when the text is a URL.
"""
import re
from urllib.request import urlopen


def secure(url):
    return re.sub("^http:", "https:", url, count=1, flags=0)


def has_host(url):
    return re.search("example", url, flags=0)


def uncalled_fetch():
    return urlopen("http://api.example.com/")
