<h1 align="center">NetworkThrottler</h1>

<p align="center">Applies bandwidth/latency presets using macOS pf + dnctl (dummynet), for testing bad-network behaviour</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/platform-macOS-000000?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/version-1.0-6f42c1" alt="Version 1.0">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
</p>

> ⚠️ **v1.0 — written but not yet verified on-device.** Test on your machine before relying on it.

Applies bandwidth/latency presets using macOS pf + dnctl (dummynet), for testing bad-network behaviour. Requires sudo. `off` clears the pf anchor. Stdlib only. Presets:  3g (780/330 kbps, 100ms) · slow (400/200 kbps, 300ms) · edge (240/200 kbps, 400ms) · off

## Screenshot

<!-- Add a screenshot at docs/screenshot.png, then uncomment:
<p align="center"><img src="docs/screenshot.png" alt="NetworkThrottler screenshot" width="640"></p>
-->
_Screenshot coming soon._

## Installation

Clone the private repository, then run the documented commands from its root. Install any dependencies listed under Requirements.

```bash
git clone https://github.com/SUDARSHANCHAUDHARI/NetworkThrottler.git
cd NetworkThrottler
```

## Usage

```bash
sudo python3 network_throttler.py 3g|slow|edge|off
python3 network_throttler.py --about
```

## Requirements

- run with `sudo` (edits system state)

## Tools catalog

Part of the private [SudarshanTechLabs Tools Catalog](https://github.com/SUDARSHANCHAUDHARI/ToolsCatalog), which tracks related utilities and portfolio readiness.

## About

**NetworkThrottler** v1.0 — part of the SudarshanTechLabs Tools collection.

Author: Sudarshan Chaudhari · Company: SudarshanTechLabs  
© 2026 SudarshanTechLabs. All rights reserved.  
[sunny.sudarshan@gmail.com](mailto:sunny.sudarshan@gmail.com)

Licensed under the [MIT License](LICENSE).
