import os
import zipfile
import tempfile
import unittest
from io import BytesIO
from odoo.tools.osutil import zip_dir

class TestOsutil(unittest.TestCase):
    def test_zip_dir_ignore_list(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create files in temp_dir
            with open(os.path.join(temp_dir, 'test.pyc'), 'w') as f:
                f.write('dummy')
            with open(os.path.join(temp_dir, 'test.txt'), 'w') as f:
                f.write('dummy')
            with open(os.path.join(temp_dir, 'test.csv'), 'w') as f:
                f.write('dummy')

            # Create a subdirectory
            sub_dir = os.path.join(temp_dir, 'subdir')
            os.mkdir(sub_dir)
            with open(os.path.join(sub_dir, 'test.txt'), 'w') as f:
                f.write('dummy')
            with open(os.path.join(sub_dir, 'ignored.csv'), 'w') as f:
                f.write('dummy')

            # Zip without custom ignore (default should skip pyc)
            stream1 = BytesIO()
            zip_dir(temp_dir, stream1)
            stream1.seek(0)
            with zipfile.ZipFile(stream1, 'r') as zipf:
                namelist = zipf.namelist()
                # Default ignores pyc, pyo, swp, DS_Store
                self.assertFalse(any(n.endswith('.pyc') for n in namelist))
                self.assertTrue(any(n.endswith('test.txt') for n in namelist))
                self.assertTrue(any(n.endswith('test.csv') for n in namelist))

            # Zip with custom ignore list (skip .txt and ignored.csv)
            stream2 = BytesIO()
            zip_dir(temp_dir, stream2, ignore_list=['.txt', 'ignored.csv'])
            stream2.seek(0)
            with zipfile.ZipFile(stream2, 'r') as zipf:
                namelist = zipf.namelist()
                self.assertFalse(any(n.endswith('.txt') for n in namelist))
                self.assertFalse(any(n.endswith('ignored.csv') for n in namelist))
                self.assertTrue(any(n.endswith('test.csv') for n in namelist))
                # Custom ignore list overrides the default ignore list, so .pyc will be included
                self.assertTrue(any(n.endswith('.pyc') for n in namelist))

if __name__ == '__main__':
    unittest.main()
