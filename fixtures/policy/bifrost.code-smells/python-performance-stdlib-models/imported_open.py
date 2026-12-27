"""Near miss: the imported `open` is not the builtin."""

from shadowed_open import open


def read_all(items, name, out):
    for item in items:
        out.append((item, open(name).read()))
