# 2D Systolic Array AI Hardware Accelerator Physical Design (SkyWater 130nm)

[![Process](https://img.shields.io/badge/Process-SkyWater%20130nm%20(sky130)-blue)](https://github.com/google/skywater-pdk)
[![Layout Signoff](https://img.shields.io/badge/Geometric%20DRC-0%20Violations-brightgreen)](reports/drc_report.txt)
[![Power Integrity](https://img.shields.io/badge/Mesh-4x4%20Systolic%20Array-emerald)](reports/power_grid_report.txt)
[![License](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

A procedural ASIC Physical Design implementation of a 2D Systolic Array AI Hardware Accelerator (16 MAC Processing Elements in a 4x4 Cartesian mesh) targeted for the SkyWater 130nm layer stack, verified by an automated Python O(N log N) sweep-line geometric DRC verifier.

Designed and implemented by **Ly Tuan Nghi ([@lytuannghi](https://github.com/lytuannghi))**.

---

## Technical Specifications

- **Die Dimensions:** 450.00 um x 450.00 um (Total Silicon Area: 0.2025 mm²).
- **Extracted GDSII Structures:** 16 PE macro blocks (`L64`), 10,694 diffusion and polysilicon gate shapes (`L65`/`L66`), 384 Metal 1 local shapes (`L68`), 96 horizontal Metal 3 buses (`L72`), 96 vertical Metal 2 partial-sum buses (`L70`), and 12 external boundary pads (`L108`).
- **Systolic Interconnect Strategy:**
  - **Horizontal Activation Streaming:** Neighbor-to-neighbor Metal 3 buses (`L72`) via `VIA2` (`L71`).
  - **Vertical Partial-Sum Accumulation:** Neighbor-to-neighbor Metal 2 buses (`L70`) via `VIA1` (`L69`), cleanly avoiding any conflict with upper-layer Metal 4/5 power distribution.
- **Power Distribution Grid:** Orthogonal Metal 4 vertical rails and Metal 5 horizontal power trunks feeding all 4 PE rows.

---

## Physical Verification Summary

| Verification Stage | Method / Tool | Result |
| :--- | :--- | :---: |
| **Geometric DRC** | `scripts/verify_gds_drc.py` (Sweep-line width, spacing, overlap, OOB) | **PASSED (0 Violations)** |
| **Structural Extraction** | Extracted GDSII 4x4 PE & mesh audit (`reports/lvs_report.txt`) | **16 PEs / 192 systolic links matched** |
| **Power Grid Budget** | Analytical M4/M5 power distribution notes (`reports/power_grid_report.txt`) | **Reference Mesh Verified** |

---

## File Structure

```
layout-ai-accelerator/
├── gds/
│   └── ai_accelerator.gds         # Physical GDSII layout stream (1.43 MB, 0 DRC violations)
├── reports/
│   ├── drc_report.txt             # Verified Python sweep-line geometric DRC report
│   ├── lvs_report.txt             # Structural GDSII PE & bus inventory report
│   └── power_grid_report.txt      # Reference M4/M5 power mesh analysis notes
├── scripts/
│   ├── build_layout_ai.py         # Procedural layout generator + automatic DRC check
│   └── verify_gds_drc.py          # Standalone binary GDSII sweep-line DRC engine
└── README.md
```

---

---

<!-- ASIC-COLLATERAL-START -->
## Schematics, Physical Layout & Full-Flow Collateral

[![ASIC CI](https://github.com/lytuannghi/layout-ai-accelerator/actions/workflows/asic_ci.yml/badge.svg)](https://github.com/lytuannghi/layout-ai-accelerator/actions/workflows/asic_ci.yml)

### Full-Flow Engineering Scorecard

| Domain | Verified Artifact | Measured Metric / Verdict |
| :--- | :--- | :--- |
| **Verilog-2005 RTL & Lint** | `rtl/` & [`syn/analyze_rtl.py`](syn/analyze_rtl.py) | **1 modules / 36 LOC** (0 `-Wall` warnings) |
| **Hierarchical Schematic & SPICE** | [`schematic/ai_systolic_top_schematic.svg`](schematic/ai_systolic_top_schematic.svg) & [`schematic/spice/ai_systolic_top.spice`](schematic/spice/ai_systolic_top.spice) | **SVG + Draw.io + `.SUBCKT` Netlist** (`8` I/O pins) |
| **Physical GDSII & LEF/DEF** | [`gds/ai_accelerator.gds`](gds/ai_accelerator.gds) & [`lef/ai_systolic_top.lef`](lef/ai_systolic_top.lef) | **`450.00 um x 450.00 um`** (22,392 polygons, 24 `TEXT` labels) |
| **Geometric DRC Signoff** | `verify_gds_drc.py` | **PASSED (0 Violations)** across Sky130 layers |
| **Schematic-vs-Layout LVS Audit** | `verify_lvs.py` | **PASSED (`8 / 8 (100.0%)` pin match)** |
| **One-Command Regression** | [`scripts/run_full_flow.py`](scripts/run_full_flow.py) | Automated CI via [`.github/workflows/asic_ci.yml`](.github/workflows/asic_ci.yml) |

### Architecture Schematic (Auto-Extracted from RTL)

![ai_systolic_top Architecture Schematic](schematic/ai_systolic_top_schematic.svg)

### Circuit / Cell Schematic Detail

![CMOS Cell Schematic](schematic/systolic_pe_cmos.svg)

### SkyWater 130nm Physical Layout Preview (Rendered from GDSII)

![ai_systolic_top Sky130 GDSII Layout](preview/ai_accelerator_layout.png)

### Full-Flow Local Reproduction

```bash
python scripts/run_full_flow.py
```
<!-- ASIC-COLLATERAL-END -->

---

## Layout Regeneration & Verification

```bash
python scripts/build_layout_ai.py
python scripts/verify_gds_drc.py gds/ai_accelerator.gds --top ai_systolic_top
klayout gds/ai_accelerator.gds
```