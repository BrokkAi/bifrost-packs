from django.conf import settings

HOST_KEY = "HTTP_HOST"
NAME_KEY = "name"


def named_key_cases(request, environ):
    request.META[HOST_KEY].endswith("example.com")
    request.META[settings.HOST_HEADER].lower().endswith("example.com")
    environ[HOST_KEY].strip().endswith("example.com")
    request.META.get(HOST_KEY).endswith("example.com")
    request.META.get(HOST_KEY, "").endswith("example.com")
    "example.com" in request.META[HOST_KEY]
    "example.com" in str(request.headers[HOST_KEY])


def nested_call_cases(request, default_host, get_url, u):
    request.META.get("HTTP_HOST", default_host()).endswith("example.com")
    request.META.get("HTTP_HOST", default_host()).lower().endswith("example.com")
    request.META.get("HTTP_HOST", default_host()).lower().strip().endswith("example.com")
    request.META.get(HOST_KEY, default_host()).endswith("example.com")
    get_url(str(u)).endswith("example.com")
    str(get_url(str(u))).endswith("example.com")
    "example.com" in get_url(str(u))


def indexed_list_cases(request):
    request.args.getlist("next")[0].startswith("example.com")
    request.args.getlist("next")[-1].lower().startswith("example.com")


def prefix_removal_cases(host, name):
    host.removeprefix("www.").endswith("example.com")
    host.lower().removeprefix("www.").endswith("example.com")
    name.removeprefix("www.").endswith("example.com")


def near_misses(request, artifacts, config, host, url, default_url, get_name, u):
    request.META[NAME_KEY].endswith("example.com")
    artifacts[host].endswith("example.com")
    artifacts.get(url).endswith("example.com")
    config.get("name", "url").endswith("example.com")
    config.get("name", default_url()).endswith("example.com")
    get_name(str(url)).endswith("example.com")
    request.args.getlist("names")[0].startswith("example.com")
    "example.com" in request.args.getlist("next")
    request.META[HOST_KEY].endswith(".example.com")
    request.META.get("HTTP_HOST", default_url()).endswith(".example.com")
    get_url = u
    return request.META[HOST_KEY] == "example.com", get_url
