"""
Tests for core WiFiPentestFramework, network models, CSV parsing, and reporting.
"""

import os
import tempfile
import unittest
from red_wifi.wifi_pentest import (
    NetworkScanner,
    ReportGenerator,
    WiFiNetwork,
    WiFiPentestFramework,
)


class TestFrameworkCore(unittest.TestCase):
    """Test core framework methods and data structures."""

    def test_network_serialization(self):
        """Test serialization and deserialization of WiFiNetwork."""
        net = WiFiNetwork(
            bssid="00:11:22:33:44:55",
            ssid="TestAP",
            channel=6,
            rssi=-45,
            encryption="WPA2/CCMP",
            band="2.4GHz",
            clients=4,
            wps=True,
        )
        d = net.to_dict()
        self.assertEqual(d["ssid"], "TestAP")
        self.assertEqual(d["clients"], 4)
        self.assertTrue(d["wps"])

        restored = WiFiNetwork.from_dict(d)
        self.assertEqual(restored.bssid, net.bssid)
        self.assertEqual(restored.ssid, net.ssid)
        self.assertEqual(restored.channel, net.channel)
        self.assertEqual(restored.encryption, net.encryption)

    def test_mock_framework_lifecycle(self):
        """Test full scan and session flow under mock simulation."""
        framework = WiFiPentestFramework("wlan0", mock=True)
        self.assertTrue(framework.initialize())

        nets = framework.scan_networks(duration=1)
        self.assertGreater(len(nets), 0)

        with tempfile.TemporaryDirectory() as tmpdir:
            sess_file = os.path.join(tmpdir, "test_session.json")
            html_file = os.path.join(tmpdir, "test_report.html")
            json_file = os.path.join(tmpdir, "test_report.json")

            self.assertTrue(framework.save_session(sess_file))
            self.assertTrue(os.path.exists(sess_file))

            # Test session restoration
            new_fw = WiFiPentestFramework("wlan0", mock=True)
            self.assertTrue(new_fw.load_session(sess_file))
            self.assertIn("scan_results", new_fw.session_data)

            # Test report generation
            reporter = ReportGenerator(framework.logger)
            self.assertTrue(reporter.generate_html_report(framework.session_data, html_file))
            self.assertTrue(os.path.exists(html_file))
            self.assertTrue(reporter.generate_json_report(framework.session_data, json_file))
            self.assertTrue(os.path.exists(json_file))

    def test_airodump_csv_parsing(self):
        """Test parsing of simulated airodump-ng CSV output."""
        sample_csv = """BSSID, First time seen, Last time seen, channel, Speed, Privacy, Cipher, Authentication, Power, # beacons, # IV, LAN IP, ID-length, ESSID, Key
AA:BB:CC:DD:EE:01, 2026-03-01 10:00:00, 2026-03-01 10:00:10, 11, 54, WPA2, CCMP, PSK, -52, 100, 2, 0.0.0.0, 10, Office_Guest, 
AA:BB:CC:DD:EE:02, 2026-03-01 10:00:00, 2026-03-01 10:00:10, 36, 54, WPA3, SAE, PSK, -65, 80, 0, 0.0.0.0, 12, Office_Secure, 

Station MAC, First time seen, Last time seen, Power, # packets, BSSID, Probed ESSIDs
11:22:33:44:55:66, 2026-03-01 10:00:01, 2026-03-01 10:00:08, -60, 24, AA:BB:CC:DD:EE:01, Office_Guest
"""
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(sample_csv)
            f_path = f.name

        try:
            framework = WiFiPentestFramework("wlan0", mock=True)
            scanner = NetworkScanner(framework.logger, "wlan0")
            parsed = scanner.parse_airodump_csv(f_path)
            self.assertEqual(len(parsed), 2)

            net1 = next(n for n in parsed if n.bssid == "AA:BB:CC:DD:EE:01")
            self.assertEqual(net1.ssid, "Office_Guest")
            self.assertEqual(net1.channel, 11)
            self.assertEqual(net1.rssi, -52)
            self.assertEqual(net1.clients, 1)

            net2 = next(n for n in parsed if n.bssid == "AA:BB:CC:DD:EE:02")
            self.assertEqual(net2.ssid, "Office_Secure")
            self.assertEqual(net2.channel, 36)
            self.assertEqual(net2.band, "5GHz")
        finally:
            if os.path.exists(f_path):
                os.remove(f_path)


if __name__ == "__main__":
    unittest.main()
