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

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, key):
        if isinstance(key, slice):
            return RecordSet(self.ids[key])
        return Record(self.ids[key], self.prefetch_ids)

rs = RecordSet(list(range(250)))

env.queries = 0
env.data_fetched = 0
env.cache.clear()

record_count = len(rs)
BATCH_SIZE = 100
writes_count = 0
for i in range(0, record_count, BATCH_SIZE):
    chunk = rs[i:i + BATCH_SIZE]
    grouped = defaultdict(list)
    for j, attach in enumerate(chunk):
        grouped[(attach.raw, attach.mimetype)].append(attach.id)

    for (raw, mimetype), attach_ids in grouped.items():
        rs.browse(attach_ids).write({'raw': raw, 'mimetype': mimetype})
        writes_count += 1

print(f"Optimized Odoo with chunks: queries={env.queries} (reading), writes={writes_count}, data_fetched={env.data_fetched}")
