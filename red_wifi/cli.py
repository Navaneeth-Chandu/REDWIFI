"""
Red WiFi CLI Entry Point
========================
Command-line interface and terminal orchestration for Red WiFi.
"""

import argparse
import json
import os
import sys
from typing import List, Optional

from red_wifi.advanced_attacks import EncryptionAnalyzer, VulnerabilityReportGenerator
from red_wifi.branding import (
    BOLD,
    CYAN,
    GREEN,
    RED,
    RESET,
    YELLOW,
    print_banner,
    print_features_matrix,
    print_logo_large,
    print_quick_commands,
)
from red_wifi.wifi_pentest import WiFiPentestFramework
from red_wifi.wifite_integration import (
    AttackMode,
    AttackStrategy,
    AutomatedAttacker,
    WifiteInteractiveMenu,
)


def create_parser() -> argparse.ArgumentParser:
    """Create command-line argument parser with all commands and flags."""
    common_p = argparse.ArgumentParser(add_help=False)
    common_p.add_argument("--verbose", "-v", action="store_true", help="Enable verbose debug output")
    common_p.add_argument(
        "--mock",
        action="store_true",
        help="Run in simulation / mock mode (safe for testing without WiFi hardware)",
    )

    parser = argparse.ArgumentParser(
        prog="red-wifi",
        description="Red WiFi - Professional WiFi Penetration Testing & Security Assessment Framework",
        epilog="Run 'red-wifi COMMAND --help' for details on specific commands.",
        parents=[common_p],
    )

    parser.add_argument("--version", action="version", version="Red WiFi v2.0.0")

    subparsers = parser.add_subparsers(dest="command", help="Operational Subcommands")

    # Scan command
    scan_p = subparsers.add_parser(
        "scan", help="Survey and scan available WiFi networks", parents=[common_p]
    )
    scan_p.add_argument("--interface", "-i", default="wlan0", help="Network interface (default: wlan0)")
    scan_p.add_argument("--duration", "-d", type=int, default=15, help="Scan duration in seconds")
    scan_p.add_argument("--band", "-b", choices=["2.4", "5", "all"], default="all", help="Frequency band")
    scan_p.add_argument("--output", "-o", default="session.json", help="Session output file")

    # Auto attack command
    auto_p = subparsers.add_parser(
        "auto", help="Automated penetration test orchestration", parents=[common_p]
    )
    auto_p.add_argument("--interface", "-i", default="wlan0", help="Network interface (default: wlan0)")
    auto_p.add_argument(
        "--mode",
        "-m",
        choices=["passive", "aggressive", "relentless", "stealth"],
        default="aggressive",
        help="Attack mode aggressiveness profile",
    )
    auto_p.add_argument("--target", "-t", help="Target specific BSSID")
    auto_p.add_argument("--wordlist", "-w", default="rockyou.txt", help="Password wordlist path")
    auto_p.add_argument(
        "--strategy",
        "-s",
        choices=["wpa", "wps", "hybrid", "all"],
        default="hybrid",
        help="Attack strategy focus",
    )

    # Crack command
    crack_p = subparsers.add_parser(
        "crack", help="Crack captured WPA handshake offline", parents=[common_p]
    )
    crack_p.add_argument("handshake", help="Path to .cap or .hc22000 capture file")
    crack_p.add_argument("--wordlist", "-w", required=True, help="Path to password dictionary")
    crack_p.add_argument("--method", "-m", choices=["hashcat", "john"], default="hashcat", help="Cracking tool")

    # Monitor commands
    mon_p = subparsers.add_parser(
        "monitor", help="Enable monitor mode on wireless adapter", parents=[common_p]
    )
    mon_p.add_argument("interface", help="Wireless network interface")

    man_p = subparsers.add_parser(
        "managed", help="Disable monitor mode and restore managed mode", parents=[common_p]
    )
    man_p.add_argument("interface", help="Wireless network interface")

    # Report command
    rep_p = subparsers.add_parser(
        "report", help="Generate HTML and JSON audit reports from session", parents=[common_p]
    )
    rep_p.add_argument("--session", "-s", default="session.json", help="Session file to render report from")
    rep_p.add_argument("--output", "-o", default="pentest_report.html", help="Output HTML report path")

    # Interactive menu command
    subparsers.add_parser("menu", help="Launch interactive wifite-style audit console", parents=[common_p])

    # Help and informational commands
    subparsers.add_parser("help", help="Display help overview", parents=[common_p])
    subparsers.add_parser("features", help="Display framework capability matrix", parents=[common_p])
    subparsers.add_parser("commands", help="Display quick command cheat sheet", parents=[common_p])
    subparsers.add_parser("banner", help="Display Red WiFi branding banner", parents=[common_p])
    subparsers.add_parser("version", help="Display version and metadata", parents=[common_p])

    return parser


def handle_scan(args: argparse.Namespace) -> int:
    """Execute spectrum survey and print formatted network summary."""
    try:
        mock = getattr(args, "mock", False)
        framework = WiFiPentestFramework(interface=args.interface, mock=mock)
        framework.initialize()

        if args.band == "2.4":
            networks = framework.scanner.scan_24ghz(args.duration)
        elif args.band == "5":
            networks = framework.scanner.scan_5ghz(args.duration)
        else:
            networks = framework.scan_networks(args.duration)

        analyzer = EncryptionAnalyzer(framework.logger)
        analysis = analyzer.analyze_network_security(networks)

        print(f"\n{BOLD}{CYAN}{'SSID':<25} {'BSSID':<18} {'CH':<4} {'RSSI':<6} {'ENCRYPTION':<15} {'WPS':<6} {'CLIENTS':<6}{RESET}")
        print("-" * 85)
        for net in networks:
            wps_str = "YES" if net.wps else "NO"
            print(f"{net.ssid:<25} {net.bssid:<18} {net.channel:<4} {net.rssi:<6} {net.encryption:<15} {wps_str:<6} {net.clients:<6}")

        print(f"\n{BOLD}Security Audit Summary:{RESET}")
        print(f"  Total Networks: {analysis['total_networks']}")
        print(f"  Critical Vulnerabilities: {RED}{analysis['critical_networks']}{RESET}")
        print(f"  High Risk: {YELLOW}{analysis['high_risk_networks']}{RESET}")
        print(f"  Hardened / Secure: {GREEN}{analysis['secure_networks']}{RESET}")

        framework.save_session(getattr(args, "output", "session.json"))
        return 0
    except Exception as e:
        print(f"{RED}[!] Scan execution error: {e}{RESET}")
        return 1


def handle_auto(args: argparse.Namespace) -> int:
    """Execute automated targeting and testing."""
    try:
        mock = getattr(args, "mock", False)
        framework = WiFiPentestFramework(interface=args.interface, mock=mock)
        framework.initialize()

        mode_map = {
            "passive": AttackMode.PASSIVE,
            "aggressive": AttackMode.AGGRESSIVE,
            "relentless": AttackMode.RELENTLESS,
            "stealth": AttackMode.STEALTH,
        }
        mode = mode_map.get(args.mode, AttackMode.AGGRESSIVE)

        strategy_map = {
            "wpa": AttackStrategy.WPA_ONLY,
            "wps": AttackStrategy.WPS_ONLY,
            "hybrid": AttackStrategy.HYBRID,
            "all": AttackStrategy.ALL,
        }
        strategy = strategy_map.get(args.strategy, AttackStrategy.HYBRID)

        framework.logger.info("Scanning for candidates...")
        networks = framework.scan_networks(15)

        attacker = AutomatedAttacker(framework)
        ranked = attacker.rank_targets(networks)

        if args.target:
            target = next((n for n in networks if n.bssid.lower() == args.target.lower()), None)
            if not target:
                print(f"{RED}[!] Target BSSID {args.target} not discovered in range.{RESET}")
                return 1
            res = attacker.attack(target, mode, strategy, args.wordlist)
            status = f"{GREEN}SUCCESS{RESET}" if res.success else f"{RED}FAILED{RESET}"
            print(f"Result for {target.ssid}: {status} ({res.method})")
        else:
            targets = [net for net, _ in ranked[:3]]
            if not targets:
                print(f"{YELLOW}[*] No suitable targets identified.{RESET}")
                return 0
            results = attacker.multi_target_attack(targets, mode, strategy, args.wordlist)
            framework.session_data["attack_results"] = [r.to_dict() for r in results]
            framework.save_session("session.json")

        return 0
    except Exception as e:
        print(f"{RED}[!] Auto attack execution error: {e}{RESET}")
        return 1


def handle_crack(args: argparse.Namespace) -> int:
    """Execute offline password cracking against handshake capture."""
    try:
        mock = getattr(args, "mock", False)
        framework = WiFiPentestFramework("wlan0", mock=mock)
        password = framework.crack_password(args.handshake, args.wordlist, method=args.method)

        if password:
            print(f"\n{GREEN}[+] PASSWORD RECOVERED: {password}{RESET}")
            return 0
        else:
            print(f"\n{YELLOW}[*] Exhausted dictionary without recovery.{RESET}")
            return 1
    except Exception as e:
        print(f"{RED}[!] Cracking error: {e}{RESET}")
        return 1


def handle_monitor(args: argparse.Namespace) -> int:
    """Enable monitor mode on specified interface."""
    try:
        framework = WiFiPentestFramework(args.interface)
        ok = framework.interface_detector.enable_monitor_mode(args.interface)
        return 0 if ok else 1
    except Exception as e:
        print(f"{RED}[!] Error: {e}{RESET}")
        return 1


def handle_managed(args: argparse.Namespace) -> int:
    """Restore managed mode on specified interface."""
    try:
        framework = WiFiPentestFramework(args.interface)
        ok = framework.interface_detector.disable_monitor_mode(args.interface)
        return 0 if ok else 1
    except Exception as e:
        print(f"{RED}[!] Error: {e}{RESET}")
        return 1


def handle_report(args: argparse.Namespace) -> int:
    """Generate reports from saved session."""
    try:
        session_file = args.session
        if not os.path.exists(session_file):
            print(f"{RED}[!] Session file '{session_file}' not found.{RESET}")
            return 1

        with open(session_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        framework = WiFiPentestFramework()
        framework.session_data = data
        framework.reporter.generate_html_report(data, args.output)
        framework.reporter.generate_json_report(data, args.output.replace(".html", ".json"))
        return 0
    except Exception as e:
        print(f"{RED}[!] Report generation error: {e}{RESET}")
        return 1


def main(argv: Optional[List[str]] = None) -> int:
    """Main CLI entrypoint."""
    parser = create_parser()
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    if not args.command or args.command in ["help", "banner"]:
        print_banner()
        print_logo_large()

    if not args.command or args.command == "help":
        parser.print_help()
        return 0
    elif args.command == "version":
        print("Red WiFi v2.0.0 (Production / Industry Ready)")
        return 0
    elif args.command == "banner":
        return 0
    elif args.command == "features":
        print_features_matrix()
        return 0
    elif args.command == "commands":
        print_quick_commands()
        return 0
    elif args.command == "menu":
        framework = WiFiPentestFramework("wlan0", mock=getattr(args, "mock", False))
        framework.initialize()
        menu = WifiteInteractiveMenu(framework)
        menu.run_interactive()
        return 0
    elif args.command == "scan":
        return handle_scan(args)
    elif args.command == "auto":
        return handle_auto(args)
    elif args.command == "crack":
        return handle_crack(args)
    elif args.command == "monitor":
        return handle_monitor(args)
    elif args.command == "managed":
        return handle_managed(args)
    elif args.command == "report":
        return handle_report(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
