class Collector:
    rows = []
    names = set()
    options = {}
    cells = []
    marks = []


class RowCollector(Collector):
    def add(self, row):
        self.rows.append(row)


class NameCollector(
    Collector,
):
    def add(self, name):
        self.names.add(name)


class GridCollector(Collector):
    class Cursor:
        def __init__(self):
            self.cells = []

    def add(self, cell):
        self.cells.append(cell)


class OwnOptions(Collector):
    def __init__(self):
        self.options = {}

    def configure(self, **kwargs):
        self.options.update(kwargs)


class State(Collector):
    def restore(self, state):
        self.__dict__.update(state)


class Marks(Collector):
    marks = []

    def __init__(self):
        self.marks = []


class ChildMarks(Marks):
    def add(self, mark):
        self.marks.append(mark)
