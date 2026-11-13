# Kali Linux Upstream Inclusion Request

This document contains the official pre-formatted submission ticket for requesting **Red WiFi** (`red-wifi`) to be packaged and included in the official Kali Linux distribution repository (`kali-rolling`).

---

## Submission Details

- **Portal:** [Kali Linux Bug Tracker](https://bugs.kali.org/)
- **Target Project:** `Kali Linux`
- **Category:** `New Tool Requests`
- **Reproducibility:** `N/A`
- **Severity:** `minor`
- **Priority:** `normal`
- **Summary:** `[New Tool] red-wifi - Professional WiFi Penetration Testing & Security Assessment Framework`

---

## Copy-Paste Submission Body

```text
[Name]: red-wifi
[Version]: 2.0.0
[Homepage]: https://github.com/Navaneeth-hacker/REDWIFI
[Download]: https://github.com/Navaneeth-hacker/REDWIFI/archive/refs/tags/v2.0.0.tar.gz
[Author]: Navaneeth Chandran <navaneeth3029@gmail.com>
[Licence]: MIT (https://github.com/Navaneeth-hacker/REDWIFI/blob/main/LICENSE)

[Description]:
Red WiFi is an industry-ready WiFi security assessment framework engineered for penetration testers, security auditors, and researchers. It automates 802.11 spectrum surveying, multi-band scanning (2.4GHz & 5GHz), exploitability target ranking, 4-way handshake extraction, and offline credential verification with executive HTML reporting and zero-hardware mock simulation mode.

Key Highlights:
- Modular Python 3 architecture with PEP 517/621 packaging.
- Automated spectrum surveying parsing standard airodump-ng data.
- Handshake capture with polling verification and EAPOL validation.
- Modern Hashcat (mode 22000 & 2500) and John the Ripper cracking integration.
- Executive HTML vulnerability report generator with remediation guidance.
- Zero-hardware mock simulation mode (--mock) allowing automated test execution without live RF adapters.
- 100% passing automated test suite (28 unit tests).

[Dependencies]:
- Build Dependencies: debhelper-compat (= 13), dh-python, python3-all, python3-setuptools, python3-wheel
- Runtime Dependencies: python3 (>= 3.8), python3-requests, python3-netaddr, python3-colorama, aircrack-ng, hashcat, john, iw
- Recommends: reaver, pixiewps, cowpatty, hcxdumptool, hcxtools, tshark, tcpdump

[Similar tools]:
wifite2, airgeddon, fern-wifi-cracker

[Activity]:
Actively developed and maintained. Official stable release v2.0.0 tagged on GitHub. Complete Debian packaging files (debian/control, debian/rules, debian/changelog, debian/copyright) are already maintained directly in the upstream git repository.

[How to install]:
Upstream repository contains standard debian/ packaging:
git clone https://github.com/Navaneeth-hacker/REDWIFI.git
cd REDWIFI
git checkout v2.0.0
dpkg-buildpackage -us -uc -b
sudo apt install ../red-wifi_2.0.0-1_all.deb

[How to use]:
1. Verify version:
   red-wifi --version

2. Run offline simulation scan:
   red-wifi scan --mock --duration 5

3. Run automated targeting assessment in mock mode:
   red-wifi auto --mock

4. Generate executive HTML report:
   red-wifi report --session session.json --output audit_report.html

5. Interactive audit console:
   red-wifi menu --mock
```

---

## Kali Review Process Timeline

1. **Submission:** You create the ticket on [bugs.kali.org](https://bugs.kali.org/).
2. **Review:** A Kali package developer checks the packaging rules, DFSG license compliance, and tool functionality.
3. **Packaging Repository:** Kali creates `https://gitlab.com/kalilinux/packages/red-wifi`.
4. **Kali Rolling Inclusion:** The package is uploaded to `kali-dev`, then propagates to `kali-rolling`. Once merged, any user can run `sudo apt install red-wifi`.
