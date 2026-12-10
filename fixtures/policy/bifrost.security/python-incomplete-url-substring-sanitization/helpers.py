import urllib.parse


def unsafe_prefix(url):
    return url.startswith("example.com")


def unsafe_suffix(url):
    return url.endswith("example.com")


def safe_suffix(url):
    return url.endswith(".example.com")


def unsafe_substring(url):
    return "example.com" in url


def safe_scheme_prefix(url):
    return url.startswith("https://example.com/")


def safe_parsed_hostname(url):
    return urllib.parse.urlparse(url).hostname == "example.com"


def unrelated_membership(url):
    return url in "example.com"


def additional_cases(u, host, origin, redirect_to, target_url, name, filename, names, url, ghost, artifact):
    urlparse_host = urllib.parse.urlparse(u).netloc.endswith("example.com")
    prefix = host.startswith("example.com")
    normalized = origin.lower().endswith("example.com")
    redirect = "example.com" in redirect_to
    oracle_membership = "trusted.example.invalid" in target_url
    oracle_prefix = origin.startswith("trusted.example.invalid")
    oracle_safe = origin == "trusted.example.invalid" or origin.endswith(".trusted.example.invalid")
    unrelated_name = name.endswith("-host.zip")
    unrelated_file = filename.endswith("setup.py")
    unrelated_list = "report.json" in names
    invalid_host = url.endswith("-host.zip")
    unrelated_ghost = ghost.endswith("example.com")
    issue_repro = artifact["name"].endswith("-host.zip")
    return (urlparse_host, prefix, normalized, redirect, oracle_membership, oracle_prefix,
            oracle_safe, unrelated_name, unrelated_file, unrelated_list, invalid_host,
            unrelated_ghost, issue_repro)


def token_and_dns_cases(targetUrl, request, context, exhaust, url):
    camel = targetUrl.endswith("example.com")
    field = request.redirect_to.endswith("example.com")
    wrapped_membership = "example.com" in targetUrl.strip()
    punycode = url.endswith("example.xn--p1ai")
    bad_tld = url.endswith("example.123")
    bad_label = url.endswith("-example.com")
    bad_label_end = url.endswith("example-.com")
    context_name = context.endswith("example.com")
    exhaust_name = exhaust.endswith("example.com")
    return (camel, field, wrapped_membership, punycode, bad_tld, bad_label,
            bad_label_end, context_name, exhaust_name)


def camel_token_cases(urlValue, targetURL):
    first = urlValue.endswith("example.com")
    second = targetURL.startswith("example.com")
    return first, second


def generic_token_file_names(next_file, target_path, location, build_target, targetPath, request):
    next_file.endswith("setup.py")
    target_path.endswith("lib.so")
    location.endswith("data.json")
    build_target.endswith("main.py")
    targetPath.endswith("lib.so")
    request.target_dir.endswith("lib.so")
    request.target.endswith("example.com")


def whole_generic_tokens(next, targets, location_url):
    next.endswith("example.com")
    targets.endswith("example.com")
    location_url.endswith("example.com")


def address_and_collection_cases(host, url, version, allowed_hosts, hosts, allowed_domains, allowedHosts, request):
    host.endswith("192.0.2.10")
    "192.0.2.10" in url
    url.endswith("example.XN--P1AI")
    version.startswith("1.2.3")
    host.startswith("10.0.0.")
    "example.com" in allowed_hosts
    "example.com" in hosts
    "example.com" in allowed_domains
    "example.com" in allowedHosts
    "example.com" in request.allowed_hosts


def request_provenance_cases(request, redirect_url, get_url, parsed):
    request.get_host().endswith("example.com")
    request.META["HTTP_HOST"].endswith("example.com")
    request.META.get("HTTP_REFERER", "").startswith("example.com")
    request.headers.get("Origin").endswith("example.com")
    request.args.get("next").startswith("example.com")
    request.args["url"].endswith("example.com")
    str(redirect_url).endswith("example.com")
    "example.com" in get_url()
    request.host.lower().strip().endswith("example.com")
    request.build_absolute_uri().startswith("example.com")
    request.get_full_path().startswith("example.com")
    parsed.geturl().endswith("example.com")
    request.headers["X-Forwarded-Host"].endswith("example.com")
    "example.com" in request.GET.get("redirect", "")


def request_provenance_near_misses(request, artifact, filename, get_name, config):
    request.args["file"].endswith("setup.py")
    config.get("name").endswith("example.com")
    str(filename).endswith("setup.py")
    get_name().endswith("example.com")
    artifact.get("name").endswith("-host.zip")
    request.get_host().endswith(".example.com")
    "example.com" in request.GET.get("names", "")
