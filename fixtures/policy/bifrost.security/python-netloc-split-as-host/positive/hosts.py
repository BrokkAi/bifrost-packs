import urllib.parse
from netrc import netrc
from urllib.parse import urlparse, urlsplit

TRUSTED = {"trusted.example"}


def direct_return(url):
    return urlparse(url).netloc.split(":")[0]


def credential_lookup(url):
    parsed = urllib.parse.urlsplit(url)
    host = parsed.netloc.split(":", 1)[0]
    return netrc().authenticators(host)


def allowlist(url):
    netloc = urlsplit(url).netloc
    return netloc.split(":")[0] in TRUSTED


def comparison(url):
    parsed = urlparse(url)
    netloc = parsed.netloc
    if netloc.rsplit(':', 1)[0] == "trusted.example":
        return True
    return False


def normalized(url):
    parsed = urlparse(url)
    host = parsed.netloc.lower().split(":")[0].strip()
    return host in TRUSTED


def normalized_local(url):
    netloc = urlparse(url).netloc.lower()
    return lookup(netloc.partition(":")[0])


def partition_targets(url):
    netloc = urlparse(url).netloc
    host, _, port = netloc.partition(":")
    return host, port


def split_targets(url):
    parsed = urlparse(url)
    host, port = parsed.netloc.split(":")
    return connect(host, port)


def unpacked_result(url):
    scheme, netloc, path, params, query, fragment = urlparse(url)
    return netloc.split(":")[0]


def separator_in_local(url):
    separator = b":"
    if isinstance(url, str):
        separator = separator.decode("ascii")
    parts = urlparse(url)
    host = parts.netloc.split(separator)[0]
    return netrc().authenticators(host)


def indexed_later(url):
    parts = urlparse(url).netloc.split(":")
    port = int(parts[1]) if len(parts) > 1 else 443
    return parts[0], port


def port_next_to_host(url):
    parsed = urlparse(url)
    host = parsed.netloc.split(":")[0]
    port = int(parsed.netloc.split(":")[1])
    return host, port


def userinfo_is_read_not_checked(url):
    parsed = urlparse(url)
    user = parsed.username
    return user, parsed.netloc.split(":")[0]


endpoint = urlparse(load_endpoint())
endpoint_host = endpoint.netloc.split(":")[0]


def port_by_index(url):
    parsed = urlparse(url)
    parts = parsed.netloc.split(":")
    port = int(parsed.netloc.split(":")[1])
    return parts[0], port


def lowercased_local(url):
    netloc = urlparse(url).netloc
    return netloc.lower().split(":")[0]


def spaced_index(url):
    return urlparse(url).netloc.split(":")[ 0 ]
