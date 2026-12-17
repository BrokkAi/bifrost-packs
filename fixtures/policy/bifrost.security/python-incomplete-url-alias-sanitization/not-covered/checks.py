import os

value = os.environ.get("APP_URL", "")
module_level = value.endswith("example.com")


def closure(request):
    h = request.get_host()

    def check():
        return h.endswith("example.com")

    return check


def walrus(request):
    if h := request.get_host():
        return h.endswith("example.com")
    return False


def second_copy(request):
    first = request.get_host()
    second = first.lower()
    return second.endswith("example.com")


def parameter(h):
    return h.endswith("example.com")


def caller(request):
    return parameter(request.get_host())
