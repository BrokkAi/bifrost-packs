from urllib.parse import urlparse

HOST_KEY = "HTTP_HOST"


def host_suffix(request):
    h = request.get_host()
    return h.endswith("example.com")


def host_membership(request):
    h = request.get_host()
    return "example.com" in h


def absolute_uri_prefix(request):
    value = request.build_absolute_uri()
    return value.startswith("example.com")


def parsed_netloc(link):
    n = urlparse(link).netloc
    if n.endswith("example.com"):
        return True
    return False


def parsed_hostname_after_try(link):
    try:
        h = urlparse(link).hostname
    except ValueError:
        h = ""
    return h.endswith("example.com")


def rebuilt_url(parts):
    value = parts.geturl()
    return "example.com" in value


def header_with_default(request):
    value = request.headers.get("Origin") or ""
    return value.startswith("example.com")


def query_value(request):
    value = request.args.get("next", "")
    return value.startswith("example.com")


def constant_key(request):
    value = request.META[HOST_KEY]
    return value.endswith("example.com")


def literal_key(request):
    value: str = request.META["HTTP_HOST"]
    return value.endswith("example.com")


def nested_default(request, default_host):
    value = request.META.get("HTTP_HOST", default_host())
    return value.endswith("example.com")


def normalized_before(request):
    h = request.get_host().lower()
    return h.endswith("example.com")


def prefix_removed(domain):
    d = domain.lower().removeprefix("www.")
    return "example.com" in d


def normalized_after(request):
    h = request.get_host()
    return h.lower().endswith("example.com") or "example.com" in h.strip()


def one_branch(request, label, flag):
    if flag:
        value = request.get_host()
    else:
        value = label
    return value.endswith("example.com")


def conditional_value(request, flag):
    h = request.get_host() if flag else ""
    return h.endswith("example.com")


def url_parameter(callback_url):
    value = callback_url
    return value.endswith("example.com")


class Middleware:
    def allowed(self, requests):
        for request in requests:
            h = request.get_host()
            if h.endswith("example.com"):
                yield h
