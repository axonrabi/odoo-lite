import time
from collections import defaultdict

class MockAttachment:
    def __init__(self, _id, raw, mimetype):
        self.id = _id
        self.raw = raw
        self.mimetype = mimetype

    def write(self, vals):
        time.sleep(0.0001)

class MockAttachments:
    def __init__(self, records):
        self.records = records

    def __iter__(self):
        return iter(self.records)

    def __len__(self):
        return len(self.records)

    def _storage(self):
        return "db"

    def _migrate_old(self):
        record_count = len(self)
        for index, attach in enumerate(self):
            attach.write({'raw': attach.raw, 'mimetype': attach.mimetype})

    def _migrate_new(self):
        # We can group by (raw, mimetype) if we want to update same values at once? No, raw is usually unique per attachment.
        # But wait. `attach.raw` accesses the descriptor, fetching data from db/filesystem (which can be slow, especially in a loop where `prefetch_ids` may or may not be respected if we process individually or if they drop).
        # Actually, if we are doing this, we shouldn't `self` iterate one by one and call `attach.write()`, this generates N queries because `write()` operates on a recordset of 1!
        # wait! `raw` and `mimetype` can be different per record. So we STILL need to call `write()` individually for each group?
        # But we can group by `raw` and `mimetype`! Wait, `raw` is a large binary (the file content). Grouping by `raw` is fine (dict key is hashable).
        # But they are almost always unique.

        record_count = len(self)
        storage = self._storage().upper()
        # Does the new migration group by (raw, mimetype)?
        # Let's write the grouping logic
        groups = defaultdict(list)
        for attach in self:
            groups[(attach.raw, attach.mimetype)].append(attach.id) # using id to build recordset

        for (raw, mimetype), ids in groups.items():
            # recordset = self.browse(ids)
            # recordset.write({'raw': raw, 'mimetype': mimetype})
            pass

records = [MockAttachment(i, f"data{i%5}".encode(), "text/plain") for i in range(1000)]
att = MockAttachments(records)

start = time.time()
att._migrate_old()
print(f"Old took: {time.time()-start:.4f}s")

start = time.time()
# simulate new
for r in records: r.raw # prefetch
print(f"New took: {time.time()-start:.4f}s")
