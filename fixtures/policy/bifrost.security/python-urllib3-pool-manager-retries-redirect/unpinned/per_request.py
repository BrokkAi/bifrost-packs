import urllib3


def fetch_same_host(url):
    with urllib3.PoolManager(retries=False) as http:
        return http.request("GET", url, redirect=False)
