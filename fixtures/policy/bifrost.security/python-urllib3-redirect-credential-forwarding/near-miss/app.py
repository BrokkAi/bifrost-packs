import urllib3
from urllib3.util import Retry


def fetch_without_redirects(url, session_cookie):
    http = urllib3.PoolManager()
    return http.request("GET", url, headers={"Cookie": session_cookie}, redirect=False)


def fetch_with_retries_off(url, session_cookie):
    http = urllib3.PoolManager()
    return http.request("GET", url, headers={"Cookie": session_cookie}, retries=False)


def fetch_with_stripping_retry(url, session_cookie):
    http = urllib3.PoolManager()
    retry = Retry(total=3, remove_headers_on_redirect=["Cookie", "Authorization", "Proxy-Authorization"])
    return http.request("GET", url, headers={"Cookie": session_cookie}, retries=retry)


def fetch_with_bearer(url, token):
    http = urllib3.PoolManager()
    return http.request("GET", url, headers={"Authorization": "Bearer " + token})


def fetch_with_debug_note(url):
    http = urllib3.PoolManager()
    return http.request("GET", url, headers={"X-Debug": "cookie: none sent"})


def fetch_same_host_only(host, path, session_cookie):
    pool = urllib3.HTTPConnectionPool(host)
    return pool.urlopen("GET", path, headers={"Cookie": session_cookie})


def fetch_redirect_setting(url, session_cookie, follow):
    http = urllib3.PoolManager()
    return http.request("GET", url, headers={"Cookie": session_cookie}, redirect=follow)


class AuditClient:
    def request(self, method, url, headers=None):
        return (method, url, headers)


def record_audit(url, session_cookie):
    return AuditClient().request("GET", url, headers={"Cookie": session_cookie})
