"""Both selected functions open a URL.

The reviewed urlopen summary for CPython 3.13.5 declares the network effect, so
each call is a finding.
"""
from urllib.request import urlopen


def fetch():
    return urlopen("http://api.example.com/")


def post(body):
    return urlopen("http://api.example.com/", body, 5)


def through_helper():
    return fetch()
