#!/usr/bin/env python3
"""
network_throttler.py — NetworkThrottler (SudarshanTechLabs)   [verified live 2026-10-18 — needs sudo]

Applies bandwidth/latency presets using macOS pf + dnctl (dummynet), for testing bad-network
behaviour. Requires sudo. `off` clears the pf anchor. Stdlib only.

Presets:  3g (780/330 kbps, 100ms) · slow (400/200 kbps, 300ms) · edge (240/200 kbps, 400ms) · off

Usage:
  sudo python3 network_throttler.py 3g|slow|edge|off
  python3 network_throttler.py --about

Note: This wires a dnctl pipe and a pf anchor. Review before use; it affects all traffic.
"""
import re
import sys
import argparse
import subprocess
from pathlib import Path

# Nested under com.apple/* so the stock /etc/pf.conf evaluates it; the main ruleset is never replaced.
ANCHOR = "com.apple/netthrottle"
TOKEN = Path("/var/run/netthrottle.pftoken")  # pf enable reference from `pfctl -E`, released on off
PRESETS = {
    "3g":   {"bw": "780Kbit/s", "delay": 100},
    "slow": {"bw": "400Kbit/s", "delay": 300},
    "edge": {"bw": "240Kbit/s", "delay": 400},
}
ABOUT = ("\n  NetworkThrottler v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def apply(preset):
    p = PRESETS[preset]
    # dummynet pipe 1
    sh(["dnctl", "pipe", "1", "config", "bw", p["bw"], "delay", str(p["delay"])])
    # `quick` is required: without it the rules load but traffic is not delayed (verified live 2026-10-18)
    anchor_rules = "dummynet out quick all pipe 1\ndummynet in quick all pipe 1\n"
    # load anchor rules only; the system ruleset stays as loaded
    sh(["pfctl", "-a", ANCHOR, "-f", "-"], input=anchor_rules)
    # take a pf enable reference; pf stays on only while some holder keeps one
    if not TOKEN.exists():
        r = sh(["pfctl", "-E"])
        m = re.search(r"Token\s*:\s*(\d+)", r.stdout + r.stderr)
        if m:
            TOKEN.write_text(m.group(1))
    print(f"  ✓ throttle '{preset}' applied ({p['bw']}, {p['delay']}ms). Run 'off' to clear.")


def off():
    sh(["pfctl", "-a", ANCHOR, "-F", "all"])
    sh(["dnctl", "-q", "flush"])
    # release only our reference; pf is disabled only if nothing else holds one
    if TOKEN.exists():
        sh(["pfctl", "-X", TOKEN.read_text().strip()])
        TOKEN.unlink()
    print("  ✓ throttle cleared")


def main():
    if "--about" in sys.argv:
        print(ABOUT); return
    ap = argparse.ArgumentParser(description="NetworkThrottler — pf/dnctl presets")
    ap.add_argument("preset", choices=list(PRESETS) + ["off"])
    a = ap.parse_args()
    if a.preset == "off":
        off()
    else:
        apply(a.preset)


if __name__ == "__main__":
    main()
