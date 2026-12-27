# Red WiFi v2.0

![Red WiFi](https://img.shields.io/badge/Red%20WiFi-2.0.0-red?style=flat-square&logo=wifi)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.8+-green?style=flat-square)
![CI](https://img.shields.io/badge/CI-Passing-brightgreen?style=flat-square)

WiFi security assessment framework for authorized penetration testing, auditing, and research. Automates 802.11 scanning, target ranking, handshake extraction, offline verification, and HTML/JSON reporting — with a hardware-free `--mock` mode for safe testing and CI.

[Documentation](docs/) · [Features](#features) · [Installation](#installation) · [Quick Start](#quick-start) · [Examples](examples/)

## Highlights

- **Automated orchestration:** Single-command scanning and multi-target assessment workflows.
- **Smart target ranking:** Exploitability scoring across 2.4 GHz and 5 GHz bands.
- **Assessment modes:** WPA/WPA2/WPA3 checks, dictionary, rule-based, hybrid, WPS, and GPU-accelerated Hashcat modes.
- **Vulnerability auditing:** Flags deprecated WEP/WPA-TKIP, unhardened APs, and vulnerable WPS configurations.
- **Reporting:** Self-contained HTML dashboards and structured JSON exports.
- **Hardware-free mock mode:** `--mock` flag across commands for offline testing and CI.
- **Packaging & tests:** PEP 517/621 packaging, unit/integration test suite, and GitHub Actions CI.

## Project Structure

```text
REDWIFI/
├── .github/                  # Issue templates & CI workflow
├── docs/                     # Technical documentation
├── examples/                 # Example scripts (basic_scan.py, automated_attack.py)
├── red_wifi/                 # Core Python package
│   ├── advanced_attacks.py   # Vulnerability analysis & WPS validation
│   ├── branding.py           # Terminal styling
│   ├── cli.py                # CLI orchestrator
│   ├── wifi_pentest.py       # Framework, scanning & reporting
│   └── wifite_integration.py # Automated workflows & interactive menu
├── tests/                    # Unit & integration tests
├── pyproject.toml
├── requirements.txt
└── setup.sh
```

## Features

| Capability | Details |
| --- | --- |
| Network scanning | 2.4 GHz & 5 GHz multi-band discovery |
| WPA/WPA2/WPA3 | Detection and security scoring |
| Handshake capture | 4-way handshake polling & verification |
| Wordlist / rule / hybrid | Aircrack-ng and Hashcat workflows |
| GPU acceleration | Hashcat modes 22000 & 2500 |
| WPS testing | Pixie Dust and PIN checksum checks |
| PMKID capture | `hcxdumptool` integration |
| Client analysis | Deauth verification & rogue AP checks |
| Mock mode | `--mock` simulation across commands |

### Attack Modes

- **Passive (10–30 min):** Listen-only capture
- **Aggressive (2–5 min):** Active deauth re-association
- **Relentless (1–2 min):** Burst deauth frames
- **Stealth (20–30 min):** Low-frequency testing

## Installation

### Prerequisites

- Linux (Ubuntu/Debian/Kali recommended) or any OS with Python 3.8+ (for `--mock` and reporting)
- Monitor-mode capable wireless interface and root/sudo access (for live RF capture)

### Setup

```bash
git clone https://github.com/Navaneeth-Chandu/REDWIFI.git
cd REDWIFI

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
pip install -e .

# Optional: full system dependency setup on Ubuntu/Kali
sudo bash setup.sh
```

### Verify

```bash
red-wifi --version
python3 -m unittest discover -s tests -v
red-wifi scan --mock --duration 5
```

## Quick Start

```bash
# Interactive console
red-wifi menu --mock

# Scan (live or simulated)
sudo red-wifi scan --interface wlan0 --duration 15
red-wifi scan --mock --duration 5

# Automated assessment
sudo red-wifi auto --interface wlan0 --mode aggressive --strategy hybrid -w rockyou.txt
sudo red-wifi auto --interface wlan0 -t 00:11:22:33:44:55 -w rockyou.txt

# Offline cracking
red-wifi crack handshake.cap -w /usr/share/wordlists/rockyou.txt --method hashcat

# HTML & JSON reporting
red-wifi report --session session.json --output audit_report.html
```

## Python API

```python
from red_wifi import WiFiPentestFramework, AutomatedAttacker, AttackMode, AttackStrategy

framework = WiFiPentestFramework(interface="wlan0", mock=True)
framework.initialize()

networks = framework.scan_networks(duration=10)
attacker = AutomatedAttacker(framework)
ranked = attacker.rank_targets(networks)

for net, score in ranked:
    print(f"{net.ssid} ({net.bssid}) - Score: {score}")

results = attacker.multi_target_attack(
    [net for net, _ in ranked[:2]],
    mode=AttackMode.AGGRESSIVE,
    strategy=AttackStrategy.HYBRID,
)

framework.session_data["attack_results"] = [r.to_dict() for r in results]
framework.generate_report("html")
framework.generate_report("json")
```

## Documentation

- [Getting Started](docs/GETTING_STARTED.md)
- [Usage Guide](docs/USAGE.md)
- [Attack Modes](docs/ATTACK_MODES.md)
- [Automation & Wifite Guide](docs/WIFITE_GUIDE.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [FAQ](docs/FAQ.md)

## Legal & Ethical Notice

> [!CAUTION]
> **Authorized testing only.** Use Red WiFi strictly on networks you own or have explicit written permission to assess. Unauthorized access to wireless networks is illegal. The authors assume no liability for misuse.

## License

Released under the [MIT License](LICENSE).
