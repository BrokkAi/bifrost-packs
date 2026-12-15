import os
from urllib.request import Request, urlopen


def fetch_request_object():
    req = Request(os.environ["FEED_URL"], headers={"Accept": "text/plain"})
    return urlopen(req)
