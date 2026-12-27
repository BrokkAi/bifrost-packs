"""Near miss: this module's `open` returns a stream that is already open."""

STREAMS = {}


def open(name):
    return STREAMS[name]


def read_all(items, name, out):
    for item in items:
        out.append((item, open(name).read()))
