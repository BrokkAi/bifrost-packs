class NameValidator:
    defaultexcludelist = ["return", "file", "print"]
    defaultdeletechars = set("~!@#$%^&*()-=+~|]}[{';: /?.>,<")

    def __init__(self, excludelist=None, deletechars=None):
        if excludelist:
            self.defaultexcludelist.extend(excludelist)
        if deletechars:
            self.defaultdeletechars.update(deletechars)


class Router:
    routes = {}

    def add(self, path, handler):
        self.routes.setdefault(path, handler)


class Report:
    rows = []
    totals = {}

    def add(self, part, result):
        self.rows.append(part.encode("utf-8").decode(self.codec.name))
        self.rows.extend([part.__class__.__name__, part.get_content_type()])
        self.totals.setdefault(part.name.lower(), result.value)

    def snapshot(self):
        self.last_rows = self.rows


class Table:
    columns = []

    class Cursor:
        def __init__(self):
            self.columns = []

    def add(self, column):
        self.columns.append(column)


class Sheet:
    cells = []

    class Cursor:
        @property
        @vendor.hook
        def setup(self):
            self.ready = True
            self.cells = []

    def add(self, cell):
        self.cells.append(cell)
