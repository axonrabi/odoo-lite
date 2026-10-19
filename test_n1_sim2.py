class MockEnv:
    def __init__(self):
        self.queries = 0
        self.data_fetched = 0
        self.cache = {}

    def read(self, ids):
        self.queries += 1
        self.data_fetched += len(ids)
        return {i: f"data{i}" for i in ids}

env = MockEnv()

class Record:
    def __init__(self, id, prefetch_ids):
        self.id = id
        self.prefetch_ids = prefetch_ids

    @property
    def raw(self):
        if self.id not in env.cache:
            to_fetch = [i for i in self.prefetch_ids if i not in env.cache]
            data = env.read(to_fetch)
            env.cache.update(data)
        return env.cache[self.id]

    def write(self, vals):
        env.cache.clear()

class RecordSet:
    def __init__(self, ids, prefetch_ids=None):
        self.ids = ids
        self.prefetch_ids = prefetch_ids or ids

    def __iter__(self):
        for i in self.ids:
            yield Record(i, self.prefetch_ids)

rs = RecordSet(list(range(100)))
for r in rs:
    r.write({'raw': r.raw})

print(f"Standard Odoo: queries={env.queries}, data_fetched={env.data_fetched}")

env.queries = 0
env.data_fetched = 0
env.cache.clear()
rs2 = RecordSet(list(range(100)))
for i in rs2.ids:
    r = Record(i, [i]) # prefetch only itself
    r.write({'raw': r.raw})

print(f"Isolated prefetch: queries={env.queries}, data_fetched={env.data_fetched}")
