"""
Tests for EncryptionAnalyzer and VulnerabilityReportGenerator.
"""

import unittest
from red_wifi.advanced_attacks import (
    EncryptionAnalyzer,
    EncryptionType,
    VulnerabilityReportGenerator,
)
from red_wifi.wifi_pentest import Logger, WiFiNetwork


class TestEncryptionAnalyzer(unittest.TestCase):
    """Test encryption analysis and security scoring."""

    def setUp(self):
        self.logger = Logger("TestAnalyzerLogger")
        self.analyzer = EncryptionAnalyzer(self.logger)

    def test_classify_encryption(self):
        """Test encryption standard classification."""
        self.assertEqual(self.analyzer.classify_encryption("Open"), EncryptionType.OPEN)
        self.assertEqual(self.analyzer.classify_encryption(""), EncryptionType.OPEN)
        self.assertEqual(self.analyzer.classify_encryption("WEP-40"), EncryptionType.WEP)
        self.assertEqual(self.analyzer.classify_encryption("WPA/TKIP"), EncryptionType.WPA)
        self.assertEqual(self.analyzer.classify_encryption("WPA2/CCMP"), EncryptionType.WPA2)
        self.assertEqual(self.analyzer.classify_encryption("WPA3-SAE"), EncryptionType.WPA3)
        self.assertEqual(self.analyzer.classify_encryption("CustomEnterprise"), EncryptionType.UNKNOWN)

    def test_assess_vulnerability_open(self):
        """Test risk score of open network."""
        net = WiFiNetwork(
            bssid="00:11:22:33:44:55",
            ssid="FreeCafe",
            channel=6,
            rssi=-50,
            encryption="Open",
            wps=False,
        )
        assessment = self.analyzer.assess_vulnerability(net)
        self.assertEqual(assessment["vulnerability_level"], "CRITICAL")
        self.assertEqual(assessment["exploitability"], 100)
        self.assertTrue(len(assessment["recommendations"]) > 0)

    def test_assess_vulnerability_wpa3(self):
        """Test risk score of WPA3 hardened network."""
        net = WiFiNetwork(
            bssid="00:11:22:33:44:66",
            ssid="SecureHQ",
            channel=36,
            rssi=-40,
            encryption="WPA3-SAE",
            wps=False,
        )
        assessment = self.analyzer.assess_vulnerability(net)
        self.assertEqual(assessment["vulnerability_level"], "LOW")
        self.assertLessEqual(assessment["exploitability"], 20)

    def test_wps_elevates_risk(self):
        """Test that enabled WPS elevates risk level."""
        net = WiFiNetwork(
            bssid="00:11:22:33:44:77",
            ssid="HomeRouter",
            channel=1,
            rssi=-65,
            encryption="WPA2",
            wps=True,
        )
        assessment = self.analyzer.assess_vulnerability(net)
        self.assertEqual(assessment["vulnerability_level"], "CRITICAL")
        self.assertIn("WPS", assessment["recommendations"][0])

    def test_zero_division_safety_in_summary(self):
        """Test that empty network assessment does not trigger ZeroDivisionError."""
        rep_gen = VulnerabilityReportGenerator(self.logger)
        empty_analysis = {
            "total_networks": 0,
            "critical_networks": 0,
            "high_risk_networks": 0,
            "medium_risk_networks": 0,
        }
        summary = rep_gen._generate_summary(empty_analysis)
        self.assertIn("Total Networks Audited: 0", summary)
        self.assertIn("0.0%", summary)


if __name__ == "__main__":
    unittest.main()
