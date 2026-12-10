import unittest
from unittest.mock import patch

from core import pip_interface


class PipInterfaceTests(unittest.TestCase):
    def test_rejects_invalid_package_names(self):
        for name in ("", "../danger", "package;other", "name with spaces"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                pip_interface.install_package(name)

    @patch("core.pip_interface._run_pip", return_value='[{"name":"demo","version":"1.0"}]')
    def test_lists_installed_packages(self, run_pip):
        self.assertEqual(
            pip_interface.list_installed_packages(),
            [{"name": "demo", "version": "1.0"}],
        )
        run_pip.assert_called_once_with(["list", "--format=json"], timeout=60)


if __name__ == "__main__":
    unittest.main()
