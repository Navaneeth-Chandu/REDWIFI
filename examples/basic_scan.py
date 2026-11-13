"""
Red WiFi Example: Basic Network Scanning
========================================
Demonstrates how to survey and audit available wireless networks.
"""

import os
import sys

# Ensure parent directory is on sys.path for direct execution
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from red_wifi import EncryptionAnalyzer, WiFiPentestFramework


def main() -> None:
    """Run basic network scan."""
    use_mock = "--mock" in sys.argv or "--demo" in sys.argv
    print("Initializing Red WiFi Framework...")
    framework = WiFiPentestFramework("wlan0", mock=use_mock)

    if not framework.initialize():
        print("Failed to initialize framework.")
        return

    # Perform network scan
    scan_time = 2 if use_mock else 15
    print(f"\nScanning for networks ({scan_time} seconds)...")
    networks = framework.scan_networks(duration=scan_time)

    # Analyze encryption security
    analyzer = EncryptionAnalyzer(framework.logger)
    analysis = analyzer.analyze_network_security(networks)

    # Display results
    print(f"\n{'SSID':<30} {'BSSID':<20} {'Channel':<10} {'Encryption':<15}")
    print("-" * 75)

    for net in networks:
        print(f"{net.ssid:<30} {net.bssid:<20} {net.channel:<10} {net.encryption:<15}")

    # Show security assessment
    print(f"\n{'SECURITY ANALYSIS':<50}")
    print("-" * 50)
    print(f"Total Networks: {analysis['total_networks']}")
    print(f"Critical: {analysis['critical_networks']}")
    print(f"High Risk: {analysis['high_risk_networks']}")
    print(f"Medium Risk: {analysis['medium_risk_networks']}")
    print(f"Secure: {analysis['secure_networks']}")

    # Save session
    print("\nSaving session...")
    framework.save_session("basic_scan_session.json")
    print("Scan complete! Output saved to basic_scan_session.json")


if __name__ == "__main__":
    main()
