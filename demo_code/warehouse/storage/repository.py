from ..domain.models import Reading

class Repository:
    def __init__(self):
        self.values: list[Reading] = []
    def save(self, reading):
        self.values.append(reading)
    def all(self):
        return list(self.values)
