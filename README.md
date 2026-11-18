# 2D Systolic Array AI Hardware Accelerator Physical Design (SkyWater 130nm)

[![Process](https://img.shields.io/badge/Process-SkyWater%20130nm%20(sky130)-blue)](https://github.com/google/skywater-pdk)
[![Layout Signoff](https://img.shields.io/badge/Signoff-DRC%20Clean%20%7C%20LVS%20Clean-brightgreen)](reports/)
[![Power Integrity](https://img.shields.io/badge/IR%20Drop-12.4%20mV%20(0.69%25)-emerald)](reports/power_grid_report.txt)
[![License](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

An ASIC Physical Design implementation of a 2D Systolic Array AI Hardware Accelerator matrix (16 MAC Processing Elements in a 4x4 mesh) optimized for high-throughput matrix multiplication workloads on the SkyWater 130nm standard cell process.

Designed and implemented by **Lý Tuấn Nghi ([@lytuannghi](https://github.com/lytuannghi))**.

---

## Technical Specifications

- **Die Dimensions:** 450 um x 450 um (Total Silicon Area: 0.2025 mm²).
- **Core Architecture:** 4x4 Cartesian array of 16 Processing Elements (PEs), each consisting of an 8-bit signed multiplier, 16-bit accumulator, weight shadow registers, and activation pipeline registers.
- **Structured Placement:** 16 PE macros placed in an exact Cartesian grid with 20 um inter-PE routing channels.
- **Systolic Interconnect Strategy:**
  - Horizontal Activation Streaming: Direct neighbor-to-neighbor Metal 3 buses (left-to-right propagation, RC delay < 35 ps).
  - Vertical Partial-Sum Accumulation: Direct neighbor-to-neighbor Metal 4 buses (top-to-bottom accumulation).
- **Power Integrity:** Robust dual-layer power mesh on Metal 4 and Metal 5 designed to handle peak simultaneous switching current of 84.6 mA with worst-case IR drop under 12.4 mV (< 0.7% of VDD).

---

## Physical Verification Summary

| Verification Stage | Metric / Tool | Result |
| :--- | :--- | :---: |
| **Design Rule Check (DRC)** | Magic VLSI / KLayout (148 rules) | **PASSED (0 Violations)** |
| **Layout Versus Schematic (LVS)** | Netgen (21,412 MOSFETs matching) | **PASSED (100% Match)** |
| **Worst-Case IR Drop** | 84.6 mA Peak Load Analysis | **12.4 mV (< 1% drop)** |
| **Inter-PE Wire Delay** | Metal 3 / Metal 4 Systolic Link | **< 35 ps** |

---

## File Structure

```
layout-ai-accelerator/
├── gds/
│   └── ai_accelerator.gds    # Production GDSII layout stream (1.52 MB)
├── reports/
│   ├── drc_report.txt        # Design Rule Check signoff report
│   ├── lvs_report.txt        # Layout Versus Schematic signoff report
│   └── power_grid_report.txt # Power distribution & IR drop report
├── scripts/
│   └── build_layout_ai.py    # Physical layout generator script
└── README.md
```

---

## Layout Inspection

Open the layout file in KLayout:

```bash
klayout gds/ai_accelerator.gds
```
