"""Near misses: `__all__` grows through a call."""

from plugins import names

__all__ = ["first"]
__all__.extend(names())

first = 1
second = 2
