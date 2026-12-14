from urllib.parse import urlparse


def dotted_suffix(request):
    h = request.get_host()
    return h == "example.com" or h.endswith(".example.com")


def exact_host(request):
    h = request.get_host()
    return h == "example.com"


def allowlist(request):
    h = request.get_host()
    return h in {"example.com", "www.example.com"}


def split_labels(request):
    labels = request.get_host().split(",")
    return "example.com" in labels


def collected_hosts(links):
    found = [urlparse(link).hostname if link else "" for link in links]
    return "example.com" in found


def full_scheme_prefix(request):
    value = request.build_absolute_uri()
    return value.startswith("https://example.com/")


def reassigned_before_check(request, label):
    value = request.get_host()
    print(value)
    value = label
    return value.endswith("example.com")


def checked_before_assignment(request, value):
    result = value.endswith("example.com")
    value = request.get_host()
    return result, value


def other_local(request, filename):
    h = request.get_host()
    return filename.endswith("setup.py"), h


def not_a_url(request, artifact):
    value = request.args.get("name")
    name = artifact["name"]
    return value.endswith("example.com"), name.endswith("example.com")


def not_a_literal(request, suffix):
    h = request.get_host()
    return h.endswith(suffix)


def reported_by_the_companion_rule(link):
    host = urlparse(link).netloc
    return host.endswith("example.com")
