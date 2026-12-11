#!/usr/bin/env python3
"""
network_throttler.py — NetworkThrottler (SudarshanTechLabs)   [verified live 2026-10-18 — needs sudo]

Applies bandwidth/latency presets using macOS pf + dnctl (dummynet), for testing bad-network
behaviour. Requires sudo. `off` clears the pf anchor. Stdlib only.

Presets (down/up, added round-trip):  3g (780/330 kbps, 100ms) · slow (400/200 kbps, 300ms) · edge (240/200 kbps, 400ms) · off

Usage:
  sudo python3 network_throttler.py 3g|slow|edge|off
  python3 network_throttler.py --about

Note: This wires two dnctl pipes (down/up) and a pf anchor. Review before use; it affects all traffic.
"""
import os
import re
import sys
import argparse
import subprocess
from pathlib import Path

# Nested under com.apple/* so the stock /etc/pf.conf evaluates it; the main ruleset is never replaced.
ANCHOR = "com.apple/netthrottle"
TOKEN = Path("/var/run/netthrottle.pftoken")  # pf enable reference from `pfctl -E`, released on off
# delay is the added round-trip time; each direction's pipe gets half of it
PRESETS = {
    "3g":   {"down": "780Kbit/s", "up": "330Kbit/s", "delay": 100},
    "slow": {"down": "400Kbit/s", "up": "200Kbit/s", "delay": 300},
    "edge": {"down": "240Kbit/s", "up": "200Kbit/s", "delay": 400},
}
ABOUT = ("\n  NetworkThrottler v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def run(cmd, **kw):
    """sh() that raises with the tool's own message when the step fails."""
    r = sh(cmd, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} failed (exit {r.returncode}): {(r.stderr or r.stdout).strip()}")
    return r


def apply(preset):
    p = PRESETS[preset]
    try:
        # dummynet pipe 1 = download (in), pipe 2 = upload (out)
        half = str(p["delay"] // 2)
        run(["dnctl", "pipe", "1", "config", "bw", p["down"], "delay", half])
        run(["dnctl", "pipe", "2", "config", "bw", p["up"], "delay", half])
        # `quick` is required: without it the rules load but traffic is not delayed (verified live 2026-10-18)
        anchor_rules = "dummynet out quick all pipe 2\ndummynet in quick all pipe 1\n"
        # load anchor rules only; the system ruleset stays as loaded
        run(["pfctl", "-a", ANCHOR, "-f", "-"], input=anchor_rules)
        # take a pf enable reference; pf stays on only while some holder keeps one
        if not TOKEN.exists():
            r = run(["pfctl", "-E"])
            m = re.search(r"Token\s*:\s*(\d+)", r.stdout + r.stderr)
            if not m:
                raise RuntimeError("pfctl -E gave no enable token")
            TOKEN.write_text(m.group(1))
    except (RuntimeError, OSError) as e:
        # never leave half-applied rules (and throttled traffic) behind a failed run
        off(quiet=True)
        sys.exit(f"  ✗ {e}\n  throttle rolled back")
    print(f"  ✓ throttle '{preset}' applied ({p['down']} down / {p['up']} up, {p['delay']}ms RTT). Run 'off' to clear.")


def off(quiet=False):
    # every step runs even if an earlier one fails, so as much as possible is cleared
    errors = []
    for cmd in (["pfctl", "-a", ANCHOR, "-F", "all"], ["dnctl", "-q", "flush"]):
        r = sh(cmd)
        if r.returncode != 0:
            errors.append(f"{' '.join(cmd)} (exit {r.returncode}): {(r.stderr or r.stdout).strip()}")
    # release only our reference; pf is disabled only if nothing else holds one
    if TOKEN.exists():
        token = TOKEN.read_text().strip()
        r = sh(["pfctl", "-X", token])
        if r.returncode != 0:
            errors.append(f"pfctl -X {token} (exit {r.returncode}): {(r.stderr or r.stdout).strip()}")
        TOKEN.unlink()
    if quiet:
        return
    if errors:
        sys.exit("  ✗ clear incomplete:\n    " + "\n    ".join(errors))
    print("  ✓ throttle cleared")


def main():
    if "--about" in sys.argv:
        print(ABOUT); return
    ap = argparse.ArgumentParser(description="NetworkThrottler — pf/dnctl presets")
    ap.add_argument("preset", choices=list(PRESETS) + ["off"])
    a = ap.parse_args()
    if os.geteuid() != 0:
        sys.exit("  ✗ needs root: run with sudo")
    if a.preset == "off":
        off()
    else:
        apply(a.preset)


if __name__ == "__main__":
    main()
