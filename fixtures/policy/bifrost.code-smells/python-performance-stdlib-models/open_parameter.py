"""Near miss: `open` is a parameter, so what it returns is not known."""


def read_all(items, open, name, out):
    for item in items:
        out.append((item, open(name).read()))
