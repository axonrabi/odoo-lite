from unittest.mock import patch
from odoo.tests.common import BaseCase
from odoo.cli.server import check_root_user

class TestServerCli(BaseCase):
    test_tags = {'standard', 'at_install'}

    @patch('odoo.cli.server.sys.stderr.write')
    @patch('getpass.getuser')
    @patch('odoo.cli.server.os.name', 'posix')
    def test_check_root_user_posix_root(self, mock_getuser, mock_write):
        mock_getuser.return_value = 'root'
        check_root_user()
        mock_write.assert_called_once_with("Running as user 'root' is a security risk.\n")

    @patch('odoo.cli.server.sys.stderr.write')
    @patch('getpass.getuser')
    @patch('odoo.cli.server.os.name', 'posix')
    def test_check_root_user_posix_not_root(self, mock_getuser, mock_write):
        mock_getuser.return_value = 'user'
        check_root_user()
        mock_write.assert_not_called()

    @patch('odoo.cli.server.sys.stderr.write')
    @patch('odoo.cli.server.os.name', 'nt')
    def test_check_root_user_nt(self, mock_write):
        check_root_user()
        mock_write.assert_not_called()
