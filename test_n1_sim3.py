from collections import defaultdict

class MockEnv:
    def __init__(self):
        self.queries = 0
        self.data_fetched = 0
        self.cache = {}

    def read(self, ids):
        self.queries += 1
        self.data_fetched += len(ids)
        return {i: f"data{i%5}" for i in ids} # 5 unique files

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

    @property
    def mimetype(self):
        return "text/plain"

    def write(self, vals):
        env.cache.clear()

class RecordSet:
    def __init__(self, ids, prefetch_ids=None):
        self.ids = ids
        self.prefetch_ids = prefetch_ids or ids

    def __iter__(self):
        for i in self.ids:
            yield Record(i, self.prefetch_ids)

    def browse(self, ids):
        return RecordSet(ids)

    def write(self, vals):
        for i in self.ids:
            Record(i, [i]).write(vals)

rs = RecordSet(list(range(100)))
# old behavior
for r in rs:
    r.write({'raw': r.raw, 'mimetype': r.mimetype})

print(f"Standard Odoo: queries={env.queries}, data_fetched={env.data_fetched}")

env.queries = 0
env.data_fetched = 0
env.cache.clear()
rs2 = RecordSet(list(range(100)))

# new behavior
grouped = defaultdict(list)
for r in rs2:
    grouped[(r.raw, r.mimetype)].append(r.id)

for (raw, mimetype), ids in grouped.items():
    rs2.browse(ids).write({'raw': raw, 'mimetype': mimetype})

writes = len(grouped)
print(f"Optimized Odoo: queries={env.queries} (reading), writes={writes}, data_fetched={env.data_fetched}")
