import odoo
from odoo.tests.common import TransactionCase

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
            } for i in range(10)
        ])

        # force db storage for test
        self.env['ir.config_parameter'].sudo().set_param('ir_attachment.location', 'db')

        # Call migration directly
        # Wait, if we use DB storage, we should create file storage attachments first?
        # Actually it doesn't matter for query count check if they just get written to

        start_queries = self.env.cr.sql_log_count
        attachments._migrate()
        end_queries = self.env.cr.sql_log_count

        print(f"\nMigration queries for {len(attachments)} attachments: {end_queries - start_queries}")
