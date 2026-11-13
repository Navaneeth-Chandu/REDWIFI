"""
Red WiFi Advanced Attacks Module
================================
Advanced wireless vulnerability analysis, encryption assessment, and security validation.
"""

import json
import os
import shutil
import subprocess
import time
from enum import Enum
from typing import Any, Dict, List, Optional

from red_wifi.branding import BOLD, CYAN, GREEN, RED, RESET, YELLOW
from red_wifi.wifi_pentest import Logger, WiFiNetwork


class EncryptionType(Enum):
    """WiFi encryption standards classification."""

    OPEN = "open"
    WEP = "wep"
    WPA = "wpa"
    WPA2 = "wpa2"
    WPA3 = "wpa3"
    UNKNOWN = "unknown"


class EncryptionAnalyzer:
    """Analyzes encryption standards and computes risk/exploitability metrics."""

    def __init__(self, logger: Logger):
        """Initialize encryption analyzer."""
        self.logger = logger

    def classify_encryption(self, encryption_str: str) -> EncryptionType:
        """Classify encryption string into standardized EncryptionType enum."""
        enc_lower = (encryption_str or "").lower()

        if not enc_lower or "open" in enc_lower or "opn" in enc_lower:
            return EncryptionType.OPEN
        if "wpa3" in enc_lower or "sae" in enc_lower:
            return EncryptionType.WPA3
        if "wpa2" in enc_lower or "ccmp" in enc_lower:
            return EncryptionType.WPA2
        if "wpa" in enc_lower or "tkip" in enc_lower:
            return EncryptionType.WPA
        if "wep" in enc_lower:
            return EncryptionType.WEP
        return EncryptionType.UNKNOWN

    def assess_vulnerability(self, network: WiFiNetwork) -> Dict[str, Any]:
        """Assess network vulnerability level and provide remediation steps."""
        enc_type = self.classify_encryption(network.encryption)

        assessment: Dict[str, Any] = {
            "network": network.ssid,
            "bssid": network.bssid,
            "channel": network.channel,
            "encryption": network.encryption,
            "type": enc_type.value,
            "vulnerability_level": "Unknown",
            "exploitability": 0,
            "recommendations": [],
        }

        if enc_type == EncryptionType.OPEN:
            assessment["vulnerability_level"] = "CRITICAL"
            assessment["exploitability"] = 100
            assessment["recommendations"].extend([
                "Network is completely unencrypted; all 802.11 payload traffic is in plaintext.",
                "Eavesdropping and evil twin MITM can be executed passively without credentials.",
                "Enforce WPA3-Personal (SAE) or 802.1X WPA3-Enterprise immediately.",
            ])

        elif enc_type == EncryptionType.WEP:
            assessment["vulnerability_level"] = "CRITICAL"
            assessment["exploitability"] = 95
            assessment["recommendations"].extend([
                "WEP uses deprecated RC4 cipher with small IV space, easily cracked within minutes via FMS/KoreK attacks.",
                "Upgrade wireless hardware and enforce WPA2/WPA3 immediately.",
            ])

        elif enc_type == EncryptionType.WPA:
            assessment["vulnerability_level"] = "HIGH"
            assessment["exploitability"] = 75
            assessment["recommendations"].extend([
                "WPA (TKIP) is deprecated and vulnerable to Beck-Tews and Ohigashi-Kuwakado attacks.",
                "Transition all access points and clients to WPA2 (AES-CCMP) or WPA3.",
            ])

        elif enc_type == EncryptionType.WPA2:
            assessment["vulnerability_level"] = "MEDIUM"
            assessment["exploitability"] = 45
            assessment["recommendations"].extend([
                "WPA2 4-way handshakes can be captured and cracked offline via dictionary/rainbow-table attacks.",
                "Enforce complex passphrases of at least 16+ characters with high entropy.",
                "Enable 802.11w Protected Management Frames (PMF) and plan migration to WPA3.",
            ])

        elif enc_type == EncryptionType.WPA3:
            assessment["vulnerability_level"] = "LOW"
            assessment["exploitability"] = 10
            assessment["recommendations"].extend([
                "WPA3 uses Simultaneous Authentication of Equals (SAE) offering forward secrecy.",
                "Ensure transition-mode APs do not downgrade clients to legacy WPA2.",
                "Keep client device and AP firmware updated.",
            ])

        if network.wps:
            # WPS significantly elevates risk regardless of base encryption
            assessment["vulnerability_level"] = "CRITICAL"
            assessment["exploitability"] = min(100, assessment["exploitability"] + 30)
            assessment["recommendations"].insert(
                0, "CRITICAL: Wi-Fi Protected Setup (WPS) is enabled; vulnerable to offline Pixie Dust & PIN bruteforce."
            )

        return assessment

    def analyze_network_security(self, networks: List[WiFiNetwork]) -> Dict[str, Any]:
        """Analyze security posture across a collection of discovered networks."""
        analysis: Dict[str, Any] = {
            "scan_time": str(time.time()),
            "total_networks": len(networks),
            "critical_networks": 0,
            "high_risk_networks": 0,
            "medium_risk_networks": 0,
            "secure_networks": 0,
            "networks": [],
        }

        for net in networks:
            assessment = self.assess_vulnerability(net)
            analysis["networks"].append(assessment)

            lvl = assessment["vulnerability_level"]
            if lvl == "CRITICAL":
                analysis["critical_networks"] += 1
            elif lvl == "HIGH":
                analysis["high_risk_networks"] += 1
            elif lvl == "MEDIUM":
                analysis["medium_risk_networks"] += 1
            else:
                analysis["secure_networks"] += 1

        return analysis


class AdvancedWPAAttacks:
    """Advanced WPA assessment techniques (PMKID extraction and frame inspection)."""

    def __init__(self, logger: Logger):
        """Initialize advanced WPA assessment."""
        self.logger = logger

    def pmkid_attack(self, bssid: str, interface: str, timeout: int = 60) -> Optional[str]:
        """Attempt PMKID extraction without requiring active client deauth."""
        self.logger.info(f"Probing {bssid} for PMKID on {interface}...")

        if not shutil.which("hcxdumptool"):
            self.logger.warning("hcxdumptool not found on system; skipping PMKID capture")
            return None

        out_pcap = f"pmkid_{bssid.replace(':', '_')}.pcapng"
        try:
            res = subprocess.run(
                [
                    "sudo",
                    "hcxdumptool",
                    "-i",
                    interface,
                    "-w",
                    out_pcap,
                    f"--filtermac={bssid}",
                    "--enable_status=1",
                ],
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            if "PMKID" in res.stdout or (os.path.exists(out_pcap) and os.path.getsize(out_pcap) > 200):
                self.logger.success(f"PMKID candidate captured: {out_pcap}")
                return out_pcap
        except subprocess.TimeoutExpired:
            if os.path.exists(out_pcap) and os.path.getsize(out_pcap) > 200:
                self.logger.success(f"PMKID captured before timeout: {out_pcap}")
                return out_pcap
        except Exception as e:
            self.logger.warning(f"PMKID query failed: {e}")

        return None

    def frame_analysis(self, cap_file: str) -> Dict[str, Any]:
        """Analyze captured 802.11 frames in pcap/cap file."""
        self.logger.info(f"Analyzing 802.11 frame composition in {cap_file}...")

        analysis: Dict[str, Any] = {
            "file": cap_file,
            "total_packets": 0,
            "management_frames": 0,
            "data_frames": 0,
            "eapol_handshakes": 0,
            "status": "Incomplete",
        }

        if not os.path.exists(cap_file):
            self.logger.error(f"Capture file does not exist: {cap_file}")
            return analysis

        if shutil.which("tshark"):
            try:
                res = subprocess.run(
                    ["tshark", "-r", cap_file, "-T", "fields", "-e", "wlan.fc.type_subtype"],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                lines = [line.strip() for line in res.stdout.splitlines() if line.strip()]
                analysis["total_packets"] = len(lines)
                analysis["status"] = "Success"
                return analysis
            except Exception as e:
                self.logger.debug(f"tshark analysis failed: {e}")

        if shutil.which("tcpdump"):
            try:
                res = subprocess.run(
                    ["tcpdump", "-r", cap_file, "-c", "2000"],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                lines = [l for l in res.stdout.splitlines() if l.strip()]
                analysis["total_packets"] = len(lines)
                analysis["status"] = "Success"
                return analysis
            except Exception as e:
                self.logger.debug(f"tcpdump analysis failed: {e}")

        # Basic file stat fallback
        analysis["total_packets"] = os.path.getsize(cap_file) // 128
        analysis["status"] = "Estimated"
        return analysis


class AdvancedWPSAttacks:
    """WPS vulnerability scanning and PIN verification logic."""

    def __init__(self, logger: Logger, interface: str):
        """Initialize WPS module."""
        self.logger = logger
        self.interface = interface

    def wps_vulnerability_scan(self, bssid: str, channel: int) -> Dict[str, Any]:
        """Scan target BSSID for WPS capability and lock status."""
        vuln: Dict[str, Any] = {
            "bssid": bssid,
            "channel": channel,
            "wps_enabled": False,
            "wps_locked": False,
            "vulnerable_versions": [],
            "possible_attacks": [],
            "risk_level": "LOW",
        }

        self.logger.info(f"Checking WPS capabilities on {bssid} (channel {channel})...")

        if shutil.which("wash"):
            try:
                res = subprocess.run(
                    ["sudo", "wash", "-i", self.interface, "-c", str(channel), "-s"],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                for line in res.stdout.splitlines():
                    if bssid.lower() in line.lower():
                        vuln["wps_enabled"] = True
                        if "yes" in line.lower() and "locked" in line.lower():
                            vuln["wps_locked"] = True
                            vuln["risk_level"] = "MEDIUM"
                        else:
                            vuln["possible_attacks"].extend(["Pixie Dust", "PIN Bruteforce"])
                            vuln["risk_level"] = "CRITICAL"
                        return vuln
            except Exception as e:
                self.logger.debug(f"wash scan error: {e}")

        # Fallback simulation/heuristic
        vuln["wps_enabled"] = False
        return vuln

    def pin_verification(self, pin: str) -> bool:
        """Verify WPS 8-digit PIN checksum according to official Wi-Fi Alliance standard."""
        pin_clean = str(pin).strip()
        if len(pin_clean) != 8 or not pin_clean.isdigit():
            return False

        accum = 0
        for i in range(7):
            digit = int(pin_clean[i])
            accum += 3 * digit if (i % 2 == 0) else digit

        checksum = (10 - (accum % 10)) % 10
        return checksum == int(pin_clean[7])


class ClientSideExploits:
    """Client-side testing utilities (fragmentation, replay, and association testing)."""

    def __init__(self, logger: Logger, interface: str):
        """Initialize client testing module."""
        self.logger = logger
        self.interface = interface

    def fake_authentication(self, bssid: str, essid: str, timeout: int = 15) -> bool:
        """Perform simulated open 802.11 association against target AP."""
        self.logger.info(f"Testing fake association with {essid} ({bssid})...")
        if not shutil.which("aireplay-ng"):
            self.logger.warning("aireplay-ng not installed; skipping fake authentication")
            return False

        try:
            res = subprocess.run(
                [
                    "sudo",
                    "aireplay-ng",
                    "--fakeauth",
                    "5",
                    "-a",
                    bssid,
                    "-e",
                    essid,
                    self.interface,
                ],
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            if "association successful" in res.stdout.lower() or "successful" in res.stdout.lower():
                self.logger.success("Fake authentication succeeded")
                return True
        except Exception as e:
            self.logger.debug(f"Fake authentication error: {e}")

        return False


class VulnerabilityReportGenerator:
    """Generates structured vulnerability assessment summaries and remediation plans."""

    def __init__(self, logger: Logger):
        """Initialize report generator."""
        self.logger = logger

    def generate_vulnerability_report(
        self, analysis: Dict[str, Any], output_file: str = "vulnerability_report.json"
    ) -> bool:
        """Generate comprehensive vulnerability JSON report."""
        report = {
            "report_title": "Red WiFi Vulnerability Assessment Report",
            "generated_at": str(time.time()),
            "analysis": analysis,
            "executive_summary": self._generate_summary(analysis),
            "recommendations": self._generate_recommendations(analysis),
        }

        try:
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2)
            self.logger.success(f"Vulnerability report generated: {output_file}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to generate report: {e}")
            return False

    def _generate_summary(self, analysis: Dict[str, Any]) -> str:
        """Generate executive risk summary safely without division by zero."""
        total = int(analysis.get("total_networks", 0))
        critical = int(analysis.get("critical_networks", 0))
        high = int(analysis.get("high_risk_networks", 0))
        medium = int(analysis.get("medium_risk_networks", 0))

        crit_pct = (critical / total * 100) if total > 0 else 0.0
        high_pct = (high / total * 100) if total > 0 else 0.0
        med_pct = (medium / total * 100) if total > 0 else 0.0

        return f"""Assessment Results:
- Total Networks Audited: {total}
- Critical Vulnerabilities: {critical} ({crit_pct:.1f}%)
- High Risk Networks: {high} ({high_pct:.1f}%)
- Medium Risk Networks: {medium} ({med_pct:.1f}%)
"""

    def _generate_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate prioritized remediation steps."""
        recs = []
        if analysis.get("critical_networks", 0) > 0:
            recs.append("PRIORITY 1: Remediate all OPEN, WEP, and WPS-enabled wireless networks immediately.")
        if analysis.get("high_risk_networks", 0) > 0:
            recs.append("PRIORITY 2: Upgrade legacy WPA-TKIP installations to WPA2-AES or WPA3-SAE.")

        recs.extend([
            "Disable WPS on all access point configurations.",
            "Enforce 16+ character passphrases with high entropy on PSK networks.",
            "Enable 802.11w Protected Management Frames (PMF) across enterprise SSIDs.",
            "Segment IoT and guest wireless traffic into isolated VLANs.",
        ])
        return recs
