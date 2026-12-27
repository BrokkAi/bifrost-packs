"""Near misses: `__all__` is computed, so the public names are not known."""

__all__ = ["first"]
__all__ += [name for name in dir() if name.startswith("plugin_")]

first = 1
second = 2
_third = 3
