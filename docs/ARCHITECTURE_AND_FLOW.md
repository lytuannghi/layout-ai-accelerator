# Architecture & Physical Design Collateral: `layout-ai-accelerator`

- **Top Module:** `ai_systolic_top`
- **Process Target:** SkyWater 130nm (`sky130_fd_sc_hd` / `sky130_fd_pr`, 1P5M)
- **RTL Scope:** 1 modules, 36 non-comment Verilog-2005 lines, 8 top-level ports
- **Die Dimensions:** `450.00 um x 450.00 um` (22,392 polygons, 24 GDSII labels)
- **Verification Status:** `iverilog -Wall -g2005` (0 warnings, self-checking TB PASS)
- **Physical Verification:** `0` geometric DRC violations | Structural LVS Pin Match: `8 / 8 (100.0%)`

## Generated Artifacts

| Layer | Artifact Path | Purpose |
| :--- | :--- | :--- |
| Top RTL Schematic | [`schematic/ai_systolic_top_schematic.svg`](../schematic/ai_systolic_top_schematic.svg) | Vector block & bus schematic parsed from Verilog RTL |
| Editable Diagram | [`schematic/ai_systolic_top_schematic.drawio`](../schematic/ai_systolic_top_schematic.drawio) | Diagrams.net / Draw.io editable architecture XML |
| SPICE / CDL Netlist | [`schematic/spice/ai_systolic_top.spice`](../schematic/spice/ai_systolic_top.spice) | Structural Sky130 `.SUBCKT` hierarchy netlist |
| Physical GDSII Stream | [`gds/ai_accelerator.gds`](../gds/ai_accelerator.gds) | SkyWater 130nm layer stack + `TEXT` pin & macro labels |
| Layout Preview PNG | [`preview/ai_accelerator_layout.png`](../preview/ai_accelerator_layout.png) | Multi-layer GDSII silicon floorplan render |
| LEF / DEF Abstracts | [`lef/ai_systolic_top.lef`](../lef/ai_systolic_top.lef), [`def/ai_systolic_top.def`](../def/ai_systolic_top.def) | LEF 5.8 macro abstract & DEF 5.8 floorplan |

## RTL Module Breakdown

| Module | Source File | LOC | Submodules Instantiated |
| :--- | :--- | ---: | :--- |
| `ai_systolic_top` | `rtl/ai_systolic_top.v` | 25 | Leaf module |

## Sign-Off Boundaries
- RTL compilation uses `iverilog -Wall -g2005` with self-checking verification testbenches.
- Geometric DRC and Structural LVS validate polygon rules, pin label alignment, macro partitions, and PDN ring separation.
- Foundry sign-off STA (post-route SPEF) and transistor-level extraction require external OpenSTA / Magic / Netgen with Sky130 PDK decks.
