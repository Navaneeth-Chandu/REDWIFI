# Red WiFi v2.0

<div align="center">

![Red WiFi Logo](https://img.shields.io/badge/Red%20WiFi-2.0.0-red?style=flat-square&logo=wifi)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.8+-green?style=flat-square)
![Build](https://img.shields.io/badge/CI-Passing-brightgreen?style=flat-square)
![Status](https://img.shields.io/badge/Status-Industry%20Ready-brightgreen?style=flat-square)

**Professional WiFi Penetration Testing & Security Assessment Framework**

[Documentation](docs/) • [Features](#features-matrix) • [Installation](#installation) • [Quick Start](#quick-start) • [Examples](examples/)

</div>

---

## Overview

Red WiFi is an industry-ready WiFi security assessment framework engineered for penetration testers, security auditors, and researchers. It automates 802.11 spectrum surveying, vulnerability scoring, handshake extraction, and offline credential verification with executive HTML reporting and a zero-hardware mock simulation mode.

### Key Highlights

- **🚀 Automated Orchestration** - One-command WiFi surveying and penetration testing
- **🎯 Smart Target Ranking** - Telemetry and exploitability scoring across 2.4GHz & 5GHz bands
- **🔒 Multi-Method Analysis** - WPA/WPA2/WPA3 assessment, dictionary, rule-based, and GPU-accelerated modes
- **🛡️ Vulnerability Auditing** - Automated detection of unhardened APs, deprecated WEP/WPA-TKIP, and vulnerable WPS
- **📊 Executive HTML Dashboards** - Self-contained, responsive HTML and structured JSON reports
- **🧪 Zero-Hardware Mock Mode** - Safe simulation mode (`--mock`) for CI/CD and offline evaluation
- **📦 Clean Architecture** - Modern PEP 517/621 packaging, 100% passing test suite, and GitHub Actions CI

---

## Architecture & Project Structure

```text
REDWIFI/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   └── workflows/
│       └── ci.yml                  # Multi-OS & multi-Python test pipeline
├── docs/                           # Complete technical documentation
│   ├── ATTACK_MODES.md
│   ├── COMPLETE_PACKAGE.md
│   ├── FAQ.md
│   ├── GETTING_STARTED.md
│   ├── TROUBLESHOOTING.md
│   ├── USAGE.md
│   └── WIFITE_GUIDE.md
├── examples/                       # Executable demonstration workflows
│   ├── basic_scan.py
│   └── automated_attack.py
├── red_wifi/                       # Core Python Package
│   ├── __init__.py                 # Package exports & metadata
│   ├── __main__.py                 # python -m red_wifi execution
│   ├── advanced_attacks.py         # Vulnerability analysis & WPS validation
│   ├── branding.py                 # ANSI styling & UI output
│   ├── cli.py                      # Multi-command CLI orchestrator
│   ├── wifi_pentest.py             # Core framework, scanning, reporting
│   ├── wifite_integration.py       # Automated attacks & interactive console
│   └── py.typed                    # PEP 561 typing marker
├── tests/                          # Comprehensive unit & integration tests
│   ├── __init__.py
│   ├── test_analyzer.py            # Encryption & security scoring tests
│   ├── test_attacker.py            # Target ranking & attack telemetry tests
│   ├── test_cli.py                 # CLI parsing and command routing tests
│   ├── test_framework.py           # Core framework, CSV parsing & reports
│   ├── test_imports.py             # Public API & metadata tests
│   └── test_wps.py                 # WPS PIN checksum verification tests
├── pyproject.toml                  # Modern PEP 517/621 configuration
├── setup.py                        # Backward-compatible distribution config
├── setup.sh                        # Linux dependency installer
├── requirements.txt                # Production dependencies
└── README.md                       # Documentation landing
```

---

## Features Matrix

### Attack Capabilities

| Feature | Status | Details |
|---------|--------|---------|
| Network Scanning | ✓ | 2.4GHz & 5GHz multi-band scanning |
| WPA/WPA2/WPA3 | ✓ | Detection and vulnerability rating |
| Handshake Capture | ✓ | 4-way handshake polling & verification |
| Dictionary Attacks | ✓ | Aircrack-ng / Hashcat wordlist cracking |
| Rule-Based Attacks | ✓ | Pattern candidate expansion |
| Hybrid Attacks | ✓ | Combined wordlist + mask |
| GPU Acceleration | ✓ | Modern Hashcat mode 22000 & 2500 |
| WPS Testing | ✓ | Pixie Dust & PIN verification |
| Client Analysis | ✓ | Deauth frame verification & rogue AP checks |
| PMKID Capture | ✓ | hcxdumptool integration |
| Safe Simulation | ✓ | Full `--mock` flag across all commands |

### Attack Modes

```
Passive   (10-30 min)   → Undetectable listen-only capture
Aggressive (2-5 min)    → Standard active deauth re-association
Relentless (1-2 min)    → Maximum burst deauth frames
Stealth   (20-30 min)   → Low-frequency evasive testing
```

---

## Installation

### Prerequisites

- Linux (Ubuntu/Debian/Kali recommended) or any OS with Python 3.8+ (for `--mock` and reporting)
- Wireless network interface with monitor mode support (for live live RF capture)
- Root/sudo access (for live raw packet injection on Linux)

### Quick Install

```bash
# Clone repository
git clone https://github.com/Navaneeth-hacker/REDWIFI.git
cd REDWIFI

# Create a virtual environment (recommended on Ubuntu 24.04+ / Debian 12+ / Kali)
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies and editable package
pip install -r requirements.txt
pip install -e .

# Or run full system setup on Ubuntu/Kali
sudo bash setup.sh
```

### Verify Installation

```bash
# Check installed version
red-wifi --version

# Run full test suite
python3 -m unittest discover -s tests -v

# Run zero-hardware simulation scan
red-wifi scan --mock --duration 5
```

---

## Quick Start

### 1. Interactive Audit Console

Launch the interactive console menu:

```bash
red-wifi menu
# Or in simulation mode:
red-wifi menu --mock
```

### 2. Wireless Spectrum Survey

```bash
# Survey 2.4GHz & 5GHz bands
sudo red-wifi scan --interface wlan0 --duration 15

# Safe dry-run / simulation
red-wifi scan --mock --duration 5
```

### 3. Automated Assessment

```bash
# Target top vulnerable APs automatically
sudo red-wifi auto --interface wlan0 --mode aggressive --strategy hybrid -w rockyou.txt

# Or target a specific BSSID
sudo red-wifi auto --interface wlan0 -t 00:11:22:33:44:55 -w rockyou.txt
```

### 4. Offline Handshake Cracking

```bash
red-wifi crack handshake.cap -w /usr/share/wordlists/rockyou.txt --method hashcat
```

### 5. Generate Executive Security Reports

```bash
# Generate HTML dashboard & JSON report from saved session
red-wifi report --session session.json --output audit_report.html
```

---

## Python API Usage

Red WiFi can be integrated programmatically into custom security pipelines:

```python
from red_wifi import WiFiPentestFramework, AutomatedAttacker, AttackMode, AttackStrategy

# Initialize framework (use mock=True for testing without hardware)
framework = WiFiPentestFramework(interface="wlan0", mock=True)
framework.initialize()

# Survey networks
networks = framework.scan_networks(duration=10)

# Rank candidates by exploitability score
attacker = AutomatedAttacker(framework)
ranked = attacker.rank_targets(networks)

for net, score in ranked:
    print(f"{net.ssid} ({net.bssid}) - Exploitability: {score}")

# Execute targeted assessment
results = attacker.multi_target_attack(
    [net for net, _ in ranked[:2]],
    mode=AttackMode.AGGRESSIVE,
    strategy=AttackStrategy.HYBRID
)

# Export executive reports
framework.session_data["attack_results"] = [r.to_dict() for r in results]
framework.generate_report("html")
framework.generate_report("json")
```

---

## Legal & Ethical Disclaimer

> [!CAUTION]
> **Authorized Testing Only:** Red WiFi is designed strictly for authorized penetration testing, vulnerability research, and security audits against networks you own or have explicit written permission to assess. Unauthorized access to wireless computer systems is illegal under national and international cybercrime legislation (e.g., Computer Fraud and Abuse Act 18 U.S.C. § 1030). The developers assume no liability for misuse.

---

## Documentation Index

- 📖 [Getting Started Guide](docs/GETTING_STARTED.md)
- 📖 [Complete Usage Guide](docs/USAGE.md)
- 📖 [Attack Modes Reference](docs/ATTACK_MODES.md)
- 📖 [Automation & Wifite Guide](docs/WIFITE_GUIDE.md)
- 📖 [Troubleshooting Guide](docs/TROUBLESHOOTING.md)
- 📖 [Frequently Asked Questions (FAQ)](docs/FAQ.md)

---

## License

Red WiFi is released under the **MIT License**. See the [LICENSE](LICENSE) file for complete terms.

---

<div align="center">

**Developed with standards for reliability, testability, and security excellence.**

[⬆ Back to Top](#red-wifi-v20)

</div>
