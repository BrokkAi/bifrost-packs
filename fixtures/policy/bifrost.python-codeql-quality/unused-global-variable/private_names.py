"""A module without `__all__`: only names that start with an underscore can be reported."""

from typing import TypeVar

_dead = 1  # finding
_overwritten = 2
_overwritten = 3  # finding, once for both

# Near misses from here on.
PUBLIC = 4
_read = 5
_T = TypeVar("_T")
_Row = dict
_by_name = 6
_cache = None
_unused_on_purpose = 7
_used_pair, _spare = 8, 9
_renamed = 10
_imported = 11
_read_by_attribute = 12


class Reader:
    def read(self):
        return _read_in_method


_read_in_method = 13


def load(value: "_Row"):
    global _cache
    _cache = value
    return _read, _used_pair, "_by_name"


def cached():
    return _cache
