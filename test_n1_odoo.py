import odoo
from odoo.tests.common import TransactionCase

class TestAttachmentMigrate(TransactionCase):
    test_tags = {'standard'}

    def test_migrate_performance(self):
        Att = self.env['ir.attachment']
        attachments = Att.create([
            {
                'name': f'test_file_{i}.txt',
                'raw': b'test content ' + str(i).encode(),
                'mimetype': 'text/plain',
                'res_model': 'res.partner',
            } for i in range(10)
        ])

        self.env.cr.execute("SELECT sum(length(db_datas)) FROM ir_attachment WHERE id IN %s", (tuple(attachments.ids),))

        self.env.registry.clear_cache()
        attachments.invalidate_recordset()

        # force DB storage
        self.env['ir.config_parameter'].sudo().set_param('ir_attachment.location', 'db')

        start_queries = self.env.cr.sql_log_count

        for index, attach in enumerate(attachments):
            vals = {'raw': attach.raw, 'mimetype': attach.mimetype}
            attach.write(vals)

        end_queries = self.env.cr.sql_log_count
        print(f"Loop took {end_queries - start_queries} queries for 10 records.")

if __name__ == '__main__':
    pass
