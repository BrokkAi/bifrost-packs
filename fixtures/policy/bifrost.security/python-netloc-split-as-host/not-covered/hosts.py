from urllib.parse import urlparse


def result_by_index(url):
    return urlparse(url)[1].split(":")[0]


def walrus(url):
    if (parsed := urlparse(url)):
        return parsed.netloc.split(":")[0]


def conditional(url):
    netloc = urlparse(url).netloc if url else "localhost"
    return netloc.split(":")[0]


def unrelated_check(url, email):
    if "@" not in email:
        raise ValueError(email)
    return urlparse(url).netloc.split(":")[0]


def unknown_next_to_urlparse(url, endpoint):
    parsed = urlparse(url)
    return parsed.path, endpoint.netloc.split(":")[0]


def port_next_to_another_index(url, items):
    parts = urlparse(url).netloc.split(":")
    return parts[1], items[0]
