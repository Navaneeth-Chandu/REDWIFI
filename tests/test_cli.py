"""
Tests for Red WiFi command-line interface.
"""

import argparse
import unittest
from red_wifi.cli import create_parser, main


class TestCLI(unittest.TestCase):
    """Test CLI parser and subcommand routing."""

    def setUp(self):
        self.parser = create_parser()

    def test_parser_subcommands_registration(self):
        """Verify all essential subcommands are registered in the CLI parser."""
        subparsers = [a for a in self.parser._actions if isinstance(a, argparse._SubParsersAction)]
        self.assertTrue(len(subparsers) > 0)
        choices = subparsers[0].choices
        expected = ["scan", "auto", "crack", "monitor", "managed", "report", "menu", "features", "commands", "version"]
        for cmd in expected:
            self.assertIn(cmd, choices)

    def test_cli_version_execution(self):
        """Test red-wifi version returns 0."""
        self.assertEqual(main(["version"]), 0)

    def test_cli_features_execution(self):
        """Test red-wifi features returns 0."""
        self.assertEqual(main(["features"]), 0)

    def test_cli_commands_execution(self):
        """Test red-wifi commands returns 0."""
        self.assertEqual(main(["commands"]), 0)

    def test_cli_scan_mock_execution(self):
        """Test red-wifi scan --mock --duration 1 executes cleanly."""
        ret = main(["scan", "--mock", "--duration", "1"])
        self.assertEqual(ret, 0)


if __name__ == "__main__":
    unittest.main()
