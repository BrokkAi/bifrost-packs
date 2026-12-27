"""Near misses: the module looks its own names up."""

_handler_open = 1


def handler(kind):
    return globals()["_handler_" + kind]
