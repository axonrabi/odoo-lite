import unittest
from unittest.mock import patch, MagicMock
import os
import odoo
from odoo.cli.server import report_configuration

class MockConfig:
    def __init__(self, has_file=True, has_upgrade_path=True, empty_env=False):
        self.rcfile = '/mock/path/odoo.conf'
        self.has_file = has_file
        self.has_upgrade_path = has_upgrade_path
        self.empty_env = empty_env

    def get(self, k):
        if k == 'upgrade_path' and self.has_upgrade_path:
            return '/mock/upgrade/path'
        return None

    def __getitem__(self, k):
        if k == 'upgrade_path' and self.has_upgrade_path:
            return '/mock/upgrade/path'

        if self.empty_env:
            return False

        return {
            'db_host': 'localhost',
            'db_port': '5432',
            'db_user': 'odoo_user'
        }.get(k)


class TestServerCli(unittest.TestCase):
    @patch('odoo.cli.server._logger.info')
    @patch('os.path.isfile')
    @patch('os.environ.get')
    def test_report_configuration(self, mock_env_get, mock_isfile, mock_logger_info):
        mock_config = MockConfig()

        # Setup mock behavior
        mock_isfile.return_value = True
        mock_env_get.side_effect = lambda k, default=None: default

        # Patch odoo.tools.config
        with patch('odoo.tools.config', mock_config):
            with patch('odoo.addons.__path__', ['/mock/addons']):
                report_configuration()

        # Assertions
        mock_logger_info.assert_any_call("Odoo version %s", odoo.release.version)
        mock_logger_info.assert_any_call("Using configuration file at " + '/mock/path/odoo.conf')
        mock_logger_info.assert_any_call("addons paths: %s", ['/mock/addons'])
        mock_logger_info.assert_any_call('upgrade path: %s', '/mock/upgrade/path')
        mock_logger_info.assert_any_call('database: %s@%s:%s', 'odoo_user', 'localhost', '5432')

    @patch('odoo.cli.server._logger.info')
    @patch('os.path.isfile')
    @patch('os.environ.get')
    def test_report_configuration_no_file_no_upgrade_env_vars(self, mock_env_get, mock_isfile, mock_logger_info):
        mock_config = MockConfig(has_file=False, has_upgrade_path=False, empty_env=True)

        # Setup mock behavior
        mock_isfile.return_value = False
        mock_env_get.side_effect = lambda k, default=None: {
            'PGHOST': 'env_host',
            'PGPORT': 'env_port',
            'PGUSER': 'env_user'
        }.get(k, default)

        # Patch odoo.tools.config
        with patch('odoo.tools.config', mock_config):
            with patch('odoo.addons.__path__', ['/mock/addons']):
                report_configuration()

        # Assertions
        mock_logger_info.assert_any_call("Odoo version %s", odoo.release.version)

        # ensure file log is NOT called
        for call in mock_logger_info.call_args_list:
            self.assertFalse(call[0][0].startswith("Using configuration file at "))
            self.assertFalse(call[0][0].startswith("upgrade path:"))

        mock_logger_info.assert_any_call("addons paths: %s", ['/mock/addons'])
        mock_logger_info.assert_any_call('database: %s@%s:%s', 'env_user', 'env_host', 'env_port')

if __name__ == '__main__':
    unittest.main()
