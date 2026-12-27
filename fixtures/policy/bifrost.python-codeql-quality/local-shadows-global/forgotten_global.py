"""A function assigns a module variable but does not declare it `global`."""

config = {}
ready = False
attempts = 0
names = []
_cache = None


def load(value):
    config = value  # finding
    _cache = value  # finding: the underscore marks private module state


def mark_ready(value):
    if value:
        ready = True  # finding


class Runner:
    def reset(self):
        attempts = 0  # finding


# Near misses from here on: the local is read, or it is not this mistake.
def build():
    config = {"a": 1}
    return config


def store(value):
    global config
    config = value


def in_closure():
    names = [1]

    def inner():
        return names

    return inner


def unpack(pair):
    names, attempts = pair
    return names


def by_name():
    names = 3
    return locals()


def loop(rows):
    for names in rows:
        pass


def parameter(config):
    pass


def helper(value):
    return value


def shadows_function(value):
    helper = value


def report():
    return config, ready, attempts, _cache
