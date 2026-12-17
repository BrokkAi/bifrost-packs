from vendor import Base


class Session(Base):
    def drop(self, key):
        self.adapters.pop(key)
