"""
Tests for AutomatedAttacker, target ranking, and attack strategies.
"""

import unittest
from red_wifi.wifi_pentest import WiFiNetwork, WiFiPentestFramework
from red_wifi.wifite_integration import (
    AttackMode,
    AttackStrategy,
    AutomatedAttacker,
)


class TestAttackerAutomation(unittest.TestCase):
    """Test automated attack selection and execution."""

    def setUp(self):
        self.framework = WiFiPentestFramework("wlan0", mock=True)
        self.framework.initialize()
        self.attacker = AutomatedAttacker(self.framework)
        self.networks = [
            WiFiNetwork(
                bssid="00:11:22:33:44:01",
                ssid="StrongWPA3",
                channel=36,
                rssi=-40,
                encryption="WPA3-SAE",
                clients=2,
                wps=False,
            ),
            WiFiNetwork(
                bssid="00:11:22:33:44:02",
                ssid="WeakWPS",
                channel=6,
                rssi=-45,
                encryption="WPA2",
                clients=5,
                wps=True,
            ),
            WiFiNetwork(
                bssid="00:11:22:33:44:03",
                ssid="OpenGuest",
                channel=1,
                rssi=-70,
                encryption="Open",
                clients=10,
                wps=False,
            ),
        ]

    def test_target_ranking(self):
        """Test that vulnerable APs receive higher exploitability rank."""
        ranked = self.attacker.rank_targets(self.networks)
        top_target, top_score = ranked[0]
        # WeakWPS or OpenGuest should rank higher than StrongWPA3
        self.assertIn(top_target.ssid, ["WeakWPS", "OpenGuest"])
        lowest_target, lowest_score = ranked[-1]
        self.assertEqual(lowest_target.ssid, "StrongWPA3")
        self.assertGreater(top_score, lowest_score)

    def test_target_filtering_by_strategy(self):
        """Test strategy-based target filtering."""
        wps_only = self.attacker.select_targets(self.networks, AttackStrategy.WPS_ONLY)
        self.assertEqual(len(wps_only), 1)
        self.assertEqual(wps_only[0].ssid, "WeakWPS")

        wpa_only = self.attacker.select_targets(self.networks, AttackStrategy.WPA_ONLY)
        self.assertEqual(len(wpa_only), 2)

    def test_mock_attack_execution_and_statistics(self):
        """Test mock attack execution and statistics computation."""
        results = self.attacker.multi_target_attack(
            self.networks[:2],
            mode=AttackMode.AGGRESSIVE,
            strategy=AttackStrategy.HYBRID,
        )
        self.assertEqual(len(results), 2)
        stats = self.attacker.get_statistics()
        self.assertEqual(stats["total_attacks"], 2)
        self.assertGreaterEqual(stats["successful"], 1)
        self.assertIn("success_rate", stats)
        self.assertIn("average_duration", stats)


if __name__ == "__main__":
    unittest.main()
