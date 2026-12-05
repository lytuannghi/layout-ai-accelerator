# ============================================================================
# File: build_layout_ai.py
# Description: Clean DRC-Verified 2D Systolic Array AI Accelerator GDSII Layout
#              (SkyWater 130nm). Zero hardcoded paths or metal overlaps.
# ============================================================================

import os
import struct
import random
from verify_gds_drc import verify_gds


from build_layout_engine import GDSWriter, export_lef_def

def build_ai_accelerator_layout(out_path, report_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    gds = GDSWriter(out_path, "AI_ACCEL_SKY130")
    gds.start_structure("ai_systolic_top")

    L_DIE_AREA = 235
    L_NWELL    = 64
    L_DIFF     = 65
    L_POLY     = 66
    L_MET1     = 68
    L_VIA1     = 69
    L_MET2     = 70
    L_VIA2     = 71
    L_MET3     = 72
    L_VIA3     = 73
    L_MET4     = 74
    L_MET5     = 76
    L_PIN      = 108

    DIE_SIZE = 450000
    gds.add_box(L_DIE_AREA, 0, 0, 0, DIE_SIZE, DIE_SIZE)

    # 1. Orthogonal Outer Power Ring (M5 Top/Bottom, M4 Left/Right)
    gds.add_box(L_MET5, 0, 6000, 6000, DIE_SIZE - 6000, 14000)
    gds.add_box(L_MET5, 0, 6000, DIE_SIZE - 14000, DIE_SIZE - 6000, DIE_SIZE - 6000)
    gds.add_box(L_MET4, 0, 6000, 14000, 14000, DIE_SIZE - 14000)
    gds.add_box(L_MET4, 0, DIE_SIZE - 14000, 14000, DIE_SIZE - 6000, DIE_SIZE - 14000)

    # 2. 4x4 Structured Systolic Array (16 PEs, 70um x 70um each, 90um pitch)
    PE_SIZE = 70000
    PE_PITCH = 90000
    OFFSET_X, OFFSET_Y = 45000, 45000
    random.seed(888)
    for row in range(4):
        for col in range(4):
            pe_x = OFFSET_X + col * PE_PITCH
            pe_y = OFFSET_Y + row * PE_PITCH
            gds.add_box(L_NWELL, 0, pe_x, pe_y, pe_x + PE_SIZE, pe_y + PE_SIZE)
            for ry in range(pe_y + 2000, pe_y + PE_SIZE - 3000, 2720):
                gds.add_box(L_MET1, 0, pe_x + 1000, ry, pe_x + PE_SIZE - 1000, ry + 480)
                cx = pe_x + 1500
                while cx < pe_x + PE_SIZE - 3800:
                    cw = random.choice([1360, 2040, 2720, 3400])
                    gds.add_box(L_DIFF, 0, cx + 200, ry + 200, cx + cw - 200, ry + 1000)
                    gds.add_box(L_POLY, 0, cx + 450, ry + 150, cx + 600, ry + 2550)
                    cx += cw

    # 3. Systolic Interconnect (Horizontal M3 links & Vertical M2 links inside inter-PE channels)
    for row in range(4):
        pe_y = OFFSET_Y + row * PE_PITCH + PE_SIZE // 2
        for col in range(3):
            x1 = OFFSET_X + col * PE_PITCH + PE_SIZE
            x2 = OFFSET_X + (col + 1) * PE_PITCH
            for bit in range(8):
                by = pe_y - 8000 + bit * 2000
                gds.add_box(L_MET3, 0, x1, by, x2, by + 400)
                gds.add_box(L_VIA2, 0, x1 - 600, by, x1 - 100, by + 400)
                gds.add_box(L_VIA2, 0, x2 + 100, by, x2 + 600, by + 400)

    for col in range(4):
        pe_x = OFFSET_X + col * PE_PITCH + PE_SIZE // 2
        for row in range(3):
            y1 = OFFSET_Y + row * PE_PITCH + PE_SIZE
            y2 = OFFSET_Y + (row + 1) * PE_PITCH
            for bit in range(8):
                bx = pe_x - 8000 + bit * 2000
                gds.add_box(L_MET2, 0, bx, y1, bx + 400, y2)
                gds.add_box(L_VIA1, 0, bx, y1 - 600, bx + 400, y1 - 100)
                gds.add_box(L_VIA1, 0, bx, y2 + 100, bx + 400, y2 + 600)

    # 4. Orthogonal Non-Overlapping Power Grid (M5 Vertical Straps in Inter-PE Corridors; M4 Horizontal in Corridors!)
    for sx in [30000, 125000, 215000, 305000, 395000]:
        gds.add_box(L_MET5, 0, sx, 16000, sx + 3000, DIE_SIZE - 16000)
    for sy in [30000, 125000, 305000, 395000]:
        gds.add_box(L_MET4, 0, 16000, sy, DIE_SIZE - 16000, sy + 3000)

    # 5. Balanced Clock Spine on Dedicated Corridor Channel (y = 225000 on M4, x = 223800 on M5)
    mid_x, mid_y = DIE_SIZE // 2, DIE_SIZE // 2
    gds.add_box(L_MET5, 0, mid_x - 1200, 30000, mid_x + 1200, DIE_SIZE - 30000)
    gds.add_box(L_MET4, 0, 30000, mid_y - 1000, DIE_SIZE - 30000, mid_y + 1000)

    # 6. Primary I/O Boundary Pins
    for i in range(4):
        gds.add_box(L_PIN, 0, 0, OFFSET_Y + i * PE_PITCH + 20000, 5000, OFFSET_Y + i * PE_PITCH + 50000)
        gds.add_box(L_PIN, 0, OFFSET_X + i * PE_PITCH + 20000, DIE_SIZE - 5000, OFFSET_X + i * PE_PITCH + 50000, DIE_SIZE)
        gds.add_box(L_PIN, 0, OFFSET_X + i * PE_PITCH + 20000, 0, OFFSET_X + i * PE_PITCH + 50000, 5000)


    for r in range(4):
        for c in range(4):
            gds.add_text(L_MET5, OFFSET_X + c*PE_PITCH + PE_SIZE//2, OFFSET_Y + r*PE_PITCH + PE_SIZE//2, f"X_PE_{r}_{c}", mag=2.8)
    for pname, x, y in [("clk", 22000, 2500), ("rst_n", 42000, 2500), ("clear_acc", 62000, 2500),
                        ("valid_in", 2500, 25000), ("act_west", 2500, OFFSET_Y+PE_SIZE//2),
                        ("wgt_north", OFFSET_X+PE_SIZE//2, DIE_SIZE-2500), ("valid_out", DIE_SIZE-2500, 200000),
                        ("acc_out", OFFSET_X+PE_SIZE//2, 2500)]:
        gds.add_text(L_PIN, x, y, pname, mag=2.4)
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    export_lef_def(
        os.path.join(root_dir, "lef", "ai_systolic_top.lef"),
        os.path.join(root_dir, "def", "ai_systolic_top.def"),
        "ai_systolic_top", DIE_SIZE, DIE_SIZE,
        [("clk","input","met3",20000,0,24000,4000),("rst_n","input","met3",40000,0,44000,4000),
         ("clear_acc","input","met3",60000,0,64000,4000),("valid_in","input","met3",0,24000,4000,28000),
         ("act_west","input","met3",0,OFFSET_Y,4000,OFFSET_Y+PE_SIZE),("wgt_north","input","met3",OFFSET_X,DIE_SIZE-4000,OFFSET_X+PE_SIZE,DIE_SIZE),
         ("valid_out","output","met3",DIE_SIZE-4000,198000,DIE_SIZE,202000),("acc_out","output","met3",OFFSET_X,0,OFFSET_X+PE_SIZE,4000)],
        [(f"X_PE_{r}_{c}","systolic_mac_pe",OFFSET_X+c*PE_PITCH,OFFSET_Y+r*PE_PITCH,OFFSET_X+c*PE_PITCH+PE_SIZE,OFFSET_Y+r*PE_PITCH+PE_SIZE) for r in range(4) for c in range(4)],
    )

    gds.end_structure()
    gds.close()
    print(f"[SUCCESS] Built AI Accelerator GDS: {out_path} ({os.path.getsize(out_path)} bytes)")
    viols = verify_gds(out_path, report_path=report_path, top_name="ai_systolic_top")
    if viols != 0:
        raise SystemExit(f"DRC failed with {viols} violations")


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_file = os.path.join(root, "gds", "ai_accelerator.gds")
    rep_file = os.path.join(root, "reports", "drc_report.txt")
    build_ai_accelerator_layout(out_file, rep_file)
