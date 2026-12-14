from vendor import Base


class Copied:
    excludes = ["return"]

    def __init__(self, extra):
        self.excludes = list(self.excludes)
        self.excludes.extend(extra)


class Immutable:
    excludes = ("return",)
    chars = frozenset("~!")

    def names(self):
        return self.excludes + ("x",)


class Registry:
    handlers = {}

    @classmethod
    def register(cls, name, fn):
        cls.handlers.setdefault(name, fn)


class Instance:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)


class Annotated:
    tags: list = []

    def tag(self, t):
        self.tags.append(t)


class Plugin:
    _instances = []

    def __init__(self):
        self._instances.append(self)


class Copy:
    defaults = []

    def __init__(self, message, result):
        self.values = []
        self.raw = message.raw_items()
        self.timezone = result.timezone
        self.names = {name.lower(): value.strip() for name, value in self.raw}

    def fill(self, part):
        self.values.append(self.defaults)
        self.values.append(part.get_content_type().encode())
        self.names.pop(part.name.lower())


class VendorChild(Base):
    entries = []

    def __init__(self):
        self.entries = []

    def add(self, entry):
        self.entries.append(entry)


class Decorated:
    results = []

    @Base.hook
    def setup(self):
        self.ready = True
        self.results = []

    def add(self, result):
        self.results.append(result)
