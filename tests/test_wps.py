"""
Tests for WPS PIN verification and WPS attacks.
"""

import unittest
from red_wifi.advanced_attacks import AdvancedWPSAttacks
from red_wifi.wifi_pentest import Logger


class TestWPSVerification(unittest.TestCase):
    """Test WPS PIN checksum calculations."""

    def setUp(self):
        self.logger = Logger("TestWPSLogger")
        self.wps = AdvancedWPSAttacks(self.logger, "wlan0")

    def test_valid_wps_pins(self):
        """Test valid WPS PIN checksums using Wi-Fi Alliance standard."""
        # 1234567 -> 3*1 + 2 + 3*3 + 4 + 3*5 + 6 + 3*7 = 60 -> checksum = 0
        self.assertTrue(self.wps.pin_verification("12345670"))

        # 0000000 -> checksum = 0
        self.assertTrue(self.wps.pin_verification("00000000"))

        # 1111111 -> 3+1+3+1+3+1+3 = 15 -> (10 - 5) % 10 = 5 -> "11111115"
        self.assertTrue(self.wps.pin_verification("11111115"))

    def test_invalid_wps_pins(self):
        """Test detection of invalid PIN checksums and malformed inputs."""
        self.assertFalse(self.wps.pin_verification("12345679"))
        self.assertFalse(self.wps.pin_verification("1234567"))  # only 7 digits
        self.assertFalse(self.wps.pin_verification("123456789"))  # 9 digits
        self.assertFalse(self.wps.pin_verification("abcdefgh"))  # non-numeric
        self.assertFalse(self.wps.pin_verification(""))


if __name__ == "__main__":
    unittest.main()
