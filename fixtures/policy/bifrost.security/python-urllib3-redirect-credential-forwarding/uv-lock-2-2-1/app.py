import urllib3


def fetch_profile(api_url, session_cookie):
    http = urllib3.PoolManager()
    return http.request("GET", api_url, headers={"Cookie": session_cookie})


def fetch_through_corporate_proxy(url, proxy_token):
    http = urllib3.PoolManager(num_pools=4)
    return http.urlopen("GET", url, headers={"proxy-authorization": proxy_token})


def fetch_feed(feed_url, session_cookie):
    return urllib3.request("GET", feed_url, headers={"Accept": "application/json", "Cookie": session_cookie})


def fetch_via_proxy(url, proxy_url, proxy_token):
    proxy = urllib3.ProxyManager(proxy_url)
    return proxy.request("GET", url, headers={"Proxy-Authorization": proxy_token}, redirect=True, retries=3)


def fetch_from_mirror(host, path, token):
    pool = urllib3.HTTPConnectionPool(host)
    return pool.urlopen("GET", path, headers={"Authorization": token}, assert_same_host=False)


def upload_report(host, path, session_cookie, body):
    pool = urllib3.HTTPSConnectionPool(host, port=443)
    return pool.request("POST", path, body=body, headers={"Cookie": session_cookie}, assert_same_host=False)
