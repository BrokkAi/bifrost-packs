"""Near misses: a compound string annotation names a type alias."""

_Key = str


def find(key: "Optional[_Key]"):
    return key
