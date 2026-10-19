import sys
import time
import logging

import odoo
from odoo.tests.common import TransactionCase

logging.getLogger('odoo').setLevel(logging.CRITICAL)

class TestAttachmentMigrate(TransactionCase):
    test_tags = {'standard'}

    def test_migrate_performance(self):
        # Create dummy attachments
        Att = self.env['ir.attachment']
        attachments = Att.create([
            {
                'name': f'test_file_{i}.txt',
                'raw': b'test content ' + str(i).encode(),
                'mimetype': 'text/plain',
                'res_model': 'res.partner',
            } for i in range(500)
        ])

        start = time.time()
        start_queries = self.env.cr.sql_log_count

        attachments._migrate()

        end_queries = self.env.cr.sql_log_count
        end = time.time()

        print(f"\nMigration took {end - start:.4f} seconds and {end_queries - start_queries} queries for {len(attachments)} attachments.")

if __name__ == '__main__':
    pass
