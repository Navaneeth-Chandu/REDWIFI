"""
Red WiFi - Professional WiFi Penetration Testing Framework
==========================================================

Red WiFi is a modular, professional-grade WiFi auditing and security
assessment framework designed for authorized security practitioners,
penetration testers, and researchers.
"""

from typing import Any, List, Optional

from red_wifi.branding import (
    Colors,
    print_banner,
    print_features_matrix,
    print_logo_large,
    print_quick_commands,
)
from red_wifi.wifi_pentest import (
    HandshakeCapturer,
    InterfaceDetector,
    Logger,
    NetworkScanner,
    PasswordCracker,
    ReportGenerator,
    WiFiNetwork,
    WiFiPentestFramework,
)
from red_wifi.wifite_integration import (
    AttackMode,
    AttackResult,
    AttackStrategy,
    AutomatedAttacker,
    ClientSideAttacks,
    WPAAttacks,
    WPSAttacks,
    WifiteInteractiveMenu,
)
from red_wifi.advanced_attacks import (
    AdvancedWPAAttacks,
    AdvancedWPSAttacks,
    ClientSideExploits,
    EncryptionAnalyzer,
    EncryptionType,
    VulnerabilityReportGenerator,
)


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entrypoint delegation."""
    from red_wifi.cli import main as _cli_main
    return _cli_main(argv)


__version__ = "2.0.0"
__author__ = "Red WiFi Contributors"
__license__ = "MIT"
__description__ = "Professional WiFi Penetration Testing Framework"

__all__ = [
    # Metadata
    "__version__",
    "__author__",
    "__license__",
    "__description__",
    # Core Framework
    "Colors",
    "Logger",
    "WiFiNetwork",
    "InterfaceDetector",
    "NetworkScanner",
    "HandshakeCapturer",
    "PasswordCracker",
    "ReportGenerator",
    "WiFiPentestFramework",
    # Automation & Attacks
    "AttackMode",
    "AttackStrategy",
    "AttackResult",
    "WPAAttacks",
    "WPSAttacks",
    "ClientSideAttacks",
    "AutomatedAttacker",
    "WifiteInteractiveMenu",
    # Advanced Assessment
    "EncryptionType",
    "EncryptionAnalyzer",
    "AdvancedWPAAttacks",
    "AdvancedWPSAttacks",
    "ClientSideExploits",
    "VulnerabilityReportGenerator",
    # Branding & UI
    "print_banner",
    "print_logo_large",
    "print_quick_commands",
    "print_features_matrix",
    # CLI
    "main",
]
