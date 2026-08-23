import re

with open('odoo/addons/base/models/ir_attachment.py', 'r') as f:
    code = f.read()

# I want to modify _migrate function
new_func = """    def _migrate(self):
        record_count = len(self)
        storage = self._storage().upper()
        for index, attach in enumerate(self):
            _logger.debug("Migrate attachment %s/%s to %s", index + 1, record_count, storage)
            # pass mimetype, to avoid recomputation
            attach.write({'raw': attach.raw, 'mimetype': attach.mimetype})"""

# wait, how should I optimize this?
# `attach.write({'raw': attach.raw, 'mimetype': attach.mimetype})`
# Doing this in a loop calls `write` N times.
# We can group records by (raw, mimetype) and call `write` on the recordset!
