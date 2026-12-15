import sys
from urllib.request import urlopen


def fetch_after_call():
    print("starting")
    return urlopen(sys.argv[1])
