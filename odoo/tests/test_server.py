from odoo.tests import BaseCase
from unittest.mock import patch
import odoo.cli.server

class TestServerCli(BaseCase):
    test_tags = ['standard', 'cli']

    def test_check_postgres_user_valid(self):
        with patch("odoo.cli.server.odoo.tools.config") as mock_config, \
             patch("odoo.cli.server.os.environ.get") as mock_env_get, \
             patch("odoo.cli.server.sys.exit") as mock_sys_exit:

            mock_config.__getitem__.return_value = "myuser"
            mock_env_get.return_value = None

            odoo.cli.server.check_postgres_user()
            mock_sys_exit.assert_not_called()

    def test_check_postgres_user_config_postgres(self):
        with patch("odoo.cli.server.odoo.tools.config") as mock_config, \
             patch("odoo.cli.server.os.environ.get") as mock_env_get, \
             patch("odoo.cli.server.sys.exit") as mock_sys_exit, \
             patch("odoo.cli.server.sys.stderr.write") as mock_stderr_write:

            mock_config.__getitem__.return_value = "postgres"
            mock_env_get.return_value = None

            odoo.cli.server.check_postgres_user()
            mock_sys_exit.assert_called_once_with(1)
            mock_stderr_write.assert_called_once()

    def test_check_postgres_user_env_postgres(self):
        with patch("odoo.cli.server.odoo.tools.config") as mock_config, \
             patch("odoo.cli.server.os.environ.get") as mock_env_get, \
             patch("odoo.cli.server.sys.exit") as mock_sys_exit, \
             patch("odoo.cli.server.sys.stderr.write") as mock_stderr_write:

            mock_config.__getitem__.return_value = None
            mock_env_get.return_value = "postgres"

            odoo.cli.server.check_postgres_user()
            mock_sys_exit.assert_called_once_with(1)
            mock_stderr_write.assert_called_once()
