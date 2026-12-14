import re
from urllib.parse import urlparse, urlsplit


def hostname(url):
    return urlparse(url).hostname


def first_label(url):
    return urlparse(url).netloc.split(".")[0]


def whole_netloc(url):
    return urlparse(url).netloc.lower()


def port_by_index(url):
    return int(urlparse(url).netloc.split(":")[1])


def port_from_the_end(url):
    parsed = urlparse(url)
    return int(parsed.netloc.rsplit(":", 1)[-1])


def port_from_partition(url):
    _, _, port = urlparse(url).netloc.partition(":")
    return port


def port_next_to_another_index(url, names):
    netloc = urlparse(url).netloc
    return names[0], int(netloc.split(":")[1])


def has_port(url, names):
    netloc = urlparse(url).netloc
    return names[0], len(netloc.split(":")) > 1


def path_prefix(url):
    return urlparse(url).path.split(":")[0]


def rejects_userinfo(url):
    netloc = urlparse(url).netloc
    if "@" in netloc:
        raise ValueError("userinfo is not allowed")
    return netloc.split(":")[0]


def accepts_only_without_userinfo(url):
    parsed = urlsplit(url)
    if "@" not in parsed.netloc:
        return parsed.netloc.split(":")[0]
    return None


def rejects_username(url):
    parsed = urlparse(url)
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("userinfo is not allowed")
    return parsed.netloc.split(":")[0]


def strips_userinfo(url):
    return urlparse(url).netloc.rsplit("@", 1)[-1].split(":")[0]


def strips_userinfo_first(url):
    netloc = urlparse(url).netloc
    netloc = netloc.rpartition("@")[2]
    return netloc.split(":")[0]


def strips_userinfo_when_present(url):
    parsed = urlparse(url)
    netloc = parsed.netloc
    if "@" in netloc:
        netloc = netloc.split("@", 1)[1]
    host, _, port = netloc.partition(":")
    return host, port


def strips_userinfo_by_pattern(url):
    netloc = re.sub(r"^.*@", "", urlparse(url).netloc)
    return netloc.split(":")[0]


def other_value(url, header):
    parsed = urlparse(url)
    return parsed.scheme, header.split(":")[0]


def same_local_name_elsewhere(address):
    parsed = address
    return parsed.split(":")[0]


class Address:
    def __init__(self, text):
        self.text = text

    def split(self, separator):
        return [self.text]


def same_method(address: Address):
    return address.split(":")[0]


checked = urlparse(load_endpoint()).netloc
if "@" in checked:
    raise SystemExit("userinfo is not allowed")
checked_host = checked.split(":")[0]
