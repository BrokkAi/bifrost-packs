"""The shape from #772: `__all__` and the names it lists are the public interface."""

__all__ = [
    "exported",  # listed over several lines
    u"listed_pair",
]
__version__ = "1.0"

exported = 1
listed_pair: int = 2

_never_used = 3  # finding
left_out = 4  # finding: `__all__` leaves it out
_first, _second = 5, 6  # finding, twice
read_by_attribute = 7
imported_elsewhere = 8
