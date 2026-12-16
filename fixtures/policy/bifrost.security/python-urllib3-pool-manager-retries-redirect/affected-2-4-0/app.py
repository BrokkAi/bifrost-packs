import urllib3
from urllib3 import PoolManager, ProxyManager
from urllib3.util import Retry

no_redirects = PoolManager(retries=False)
no_retries = urllib3.PoolManager(retries=0)
redirect_policy = PoolManager(retries=Retry(redirect=0))
redirect_off = PoolManager(num_pools=4, retries=Retry(connect=3, redirect=False))
total_off = PoolManager(retries=Retry(total=False))
positional_total = PoolManager(retries=Retry(0))
proxied = ProxyManager("http://proxy.internal:3128", retries=False)
from_url = urllib3.proxy_from_url("http://proxy.internal:3128", retries=Retry(redirect=0))

default_pool = PoolManager()
three_retries = PoolManager(retries=Retry(3))
five_redirects = PoolManager(retries=Retry(redirect=5))
explicit_none = PoolManager(retries=None)
connection_pool = urllib3.HTTPConnectionPool("internal.example", retries=False)


def fetch(url):
    return default_pool.request("GET", url, retries=False)
