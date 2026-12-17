class Mail:
    def __init__(self, message, result):
        self.values = []
        self.raw = message.raw_items()
        self.timezone = result.timezone
        self.names = {name.lower(): value.strip() for name, value in self.raw}

    def fill(self, part):
        self.values.append(part.get_content_type().encode("utf-8").decode())
        self.values.extend([part.__class__.__name__, self.timezone.value])
        self.names.setdefault(part.name.lower(), []).append(part)
        self.names.pop(part.name.lower())


class Registry:
    _hooks = []

    def register(self, hook):
        self._hooks.append(hook.target)
