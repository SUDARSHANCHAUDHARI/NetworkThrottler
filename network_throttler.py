#!/usr/bin/env python3
"""
network_throttler.py — NetworkThrottler (SudarshanTechLabs)   [UNVERIFIED — needs sudo]

Applies bandwidth/latency presets using macOS pf + dnctl (dummynet), for testing bad-network
behaviour. Requires sudo. `off` clears the pf anchor. Stdlib only.

Presets:  3g (780/330 kbps, 100ms) · slow (400/200 kbps, 300ms) · edge (240/200 kbps, 400ms) · off

Usage:
  sudo python3 network_throttler.py 3g|slow|edge|off
  python3 network_throttler.py --about

Note: This wires a dnctl pipe and a pf anchor. Review before use; it affects all traffic.
"""
import sys
import argparse
import subprocess

ANCHOR = "netthrottle"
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
    rules = f"dummynet-anchor \"{ANCHOR}\"\nanchor \"{ANCHOR}\"\n"
    anchor_rules = "dummynet out all pipe 1\ndummynet in all pipe 1\n"
    # load anchor rules
    sh(["pfctl", "-a", ANCHOR, "-f", "-"], input=anchor_rules)
    # ensure main rules reference the anchor + enable pf
    sh(["pfctl", "-f", "-"], input=rules)
    sh(["pfctl", "-E"])
    print(f"  ✓ throttle '{preset}' applied ({p['bw']}, {p['delay']}ms). Run 'off' to clear.")


def off():
    sh(["pfctl", "-a", ANCHOR, "-F", "all"])
    sh(["dnctl", "-q", "flush"])
    sh(["pfctl", "-d"])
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
