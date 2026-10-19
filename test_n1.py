import time
from collections import defaultdict

# simulate Odoo cache invalidation on write

class Record:
    def __init__(self, id):
        self.id = id
        self._raw = None

class RecordSet:
    def __init__(self, records):
        self.records = records

def migrate(self):
    # simulate
    pass
