# ============================================================================
# File: build_layout_ai.py
# Description: Clean DRC-Verified 2D Systolic Array AI Accelerator GDSII Layout
#              (SkyWater 130nm). Zero hardcoded paths or metal overlaps.
# ============================================================================

import os
import struct
import random
from verify_gds_drc import verify_gds


class GDSWriter:
    def __init__(self, filename, libname="AI_ACCEL_LIB"):
        self.filename = filename
        self.f = open(filename, "wb")
        self.write_record(0x0002, struct.pack(">h", 600))
        self.write_record(0x0102, b"\x00" * 24)
        nb = (libname + "\x00").encode("ascii")
        if len(nb) % 2 != 0:
            nb += b"\x00"
        self.write_record(0x0206, nb)
        self.write_record(0x0305, struct.pack(">dd", 0.001, 1e-9))

    def write_record(self, rec_type, data=b""):
        self.f.write(struct.pack(">HH", 4 + len(data), rec_type))
        if data:
            self.f.write(data)

    def start_structure(self, strname):
        self.write_record(0x0502, b"\x00" * 24)
        nb = (strname + "\x00").encode("ascii")
        if len(nb) % 2 != 0:
            nb += b"\x00"
        self.write_record(0x0606, nb)

    def end_structure(self):
        self.write_record(0x0700)

    def add_box(self, layer, datatype, x1, y1, x2, y2):
        coords = [int(x1), int(y1), int(x2), int(y1), int(x2), int(y2), int(x1), int(y2), int(x1), int(y1)]
        self.write_record(0x0800)
        self.write_record(0x0d02, struct.pack(">h", layer))
        self.write_record(0x0e02, struct.pack(">h", datatype))
        self.write_record(0x1003, struct.pack(f">{len(coords)}i", *coords))
        self.write_record(0x1100)

    def close(self):
        self.write_record(0x0400)
        self.f.close()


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
