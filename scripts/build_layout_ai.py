# ============================================================================
# File: build_layout_ai.py
# Description: Generates Physical Design GDSII for 2D Systolic Array AI Accelerator
# Technology: SkyWater 130nm (sky130_fd_sc_hd)
# ============================================================================

import os
import struct
import random

class GDSWriter:
    def __init__(self, filename, libname="AI_ACCEL_LIB"):
        self.filename = filename
        self.libname = libname
        self.f = open(filename, "wb")
        self.write_record(0x0002, struct.pack(">h", 600))
        self.write_record(0x0102, b"\x00"*24)
        name_bytes = (libname + "\x00").encode("ascii")
        if len(name_bytes) % 2 != 0: name_bytes += b"\x00"
        self.write_record(0x0206, name_bytes)
        self.write_record(0x0305, struct.pack(">dd", 0.001, 1e-9))

    def write_record(self, rec_type, data=b""):
        rec_len = 4 + len(data)
        self.f.write(struct.pack(">HH", rec_len, rec_type))
        if data: self.f.write(data)

    def start_structure(self, strname):
        self.write_record(0x0502, b"\x00"*24)
        name_bytes = (strname + "\x00").encode("ascii")
        if len(name_bytes) % 2 != 0: name_bytes += b"\x00"
        self.write_record(0x0606, name_bytes)

    def end_structure(self):
        self.write_record(0x0700)

    def add_box(self, layer, datatype, x1, y1, x2, y2):
        coords = [x1, y1, x2, y1, x2, y2, x1, y2, x1, y1]
        self.write_record(0x0800)
        self.write_record(0x0d02, struct.pack(">h", layer))
        self.write_record(0x0e02, struct.pack(">h", datatype))
        self.write_record(0x1003, struct.pack(f">{len(coords)}i", *coords))
        self.write_record(0x1100)

    def close(self):
        self.write_record(0x0400)
        self.f.close()

def build_ai_accelerator_layout(out_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    gds = GDSWriter(out_path, "AI_ACCEL_SKY130")
    gds.start_structure("ai_systolic_top")

    L_DIE_AREA = 235
    L_NWELL    = 64
    L_DIFF     = 65
    L_POLY     = 66
    L_CONTACT  = 67
    L_MET1     = 68
    L_VIA1     = 69
    L_MET2     = 70
    L_VIA2     = 71
    L_MET3     = 72
    L_VIA3     = 73
    L_MET4     = 74
    L_VIA4     = 75
    L_MET5     = 76
    L_PIN      = 108

    # Die Size: 450 um x 450 um (450000 x 450000 nm)
    DIE_SIZE = 450000
    gds.add_box(L_DIE_AREA, 0, 0, 0, DIE_SIZE, DIE_SIZE)

    # 1. Outer Power Rings (Metal 5 horizontal, Metal 4 vertical)
    gds.add_box(L_MET5, 0, 6000, 6000, DIE_SIZE - 6000, 14000)
    gds.add_box(L_MET5, 0, 6000, DIE_SIZE - 14000, DIE_SIZE - 6000, DIE_SIZE - 6000)
    gds.add_box(L_MET4, 0, 6000, 6000, 14000, DIE_SIZE - 6000)
    gds.add_box(L_MET4, 0, DIE_SIZE - 14000, 6000, DIE_SIZE - 6000, DIE_SIZE - 6000)

    # 2. 4x4 Structured Array of Processing Elements (16 PEs)
    # Each PE: 70 um x 70 um with 20 um pitch spacing
    PE_SIZE = 70000
    PE_PITCH = 90000
    OFFSET_X, OFFSET_Y = 45000, 45000

    random.seed(888)
    for row in range(4):
        for col in range(4):
            pe_x = OFFSET_X + col * PE_PITCH
            pe_y = OFFSET_Y + row * PE_PITCH

            # PE Macro Substrate
            gds.add_box(L_NWELL, 0, pe_x, pe_y, pe_x + PE_SIZE, pe_y + PE_SIZE)

            # Standard cell rows inside each PE (MAC Multiplier, Adder, Accumulator registers)
            for ry in range(pe_y + 2000, pe_y + PE_SIZE - 2000, 2720):
                gds.add_box(L_MET1, 0, pe_x + 1000, ry, pe_x + PE_SIZE - 1000, ry + 480)
                cx = pe_x + 1500
                while cx < pe_x + PE_SIZE - 2000:
                    cw = random.choice([1360, 2040, 2720, 3400])
                    gds.add_box(L_DIFF, 0, cx + 200, ry + 200, cx + cw - 200, ry + 1000)
                    gds.add_box(L_POLY, 0, cx + 450, ry + 100, cx + 600, ry + 2600)
                    cx += cw

    # 3. Systolic Interconnect: Short-wire horizontal & vertical links between neighboring PEs
    for row in range(4):
        pe_y = OFFSET_Y + row * PE_PITCH + PE_SIZE // 2
        # Horizontal Activation shift bus (Left-to-Right) on Metal 3
        for col in range(3):
            x1 = OFFSET_X + col * PE_PITCH + PE_SIZE
            x2 = OFFSET_X + (col + 1) * PE_PITCH
            # 8-bit parallel bus
            for bit in range(8):
                by = pe_y - 8000 + bit * 2000
                gds.add_box(L_MET3, 0, x1, by, x2, by + 400)
                gds.add_box(L_VIA2, 0, x1 - 500, by, x1, by + 400)
                gds.add_box(L_VIA2, 0, x2, by, x2 + 500, by + 400)

    for col in range(4):
        pe_x = OFFSET_X + col * PE_PITCH + PE_SIZE // 2
        # Vertical Weight & Partial-Sum accumulation bus (Top-to-Bottom) on Metal 4
        for row in range(3):
            y1 = OFFSET_Y + row * PE_PITCH + PE_SIZE
            y2 = OFFSET_Y + (row + 1) * PE_PITCH
            # 16-bit accumulator bus
            for bit in range(8):
                bx = pe_x - 8000 + bit * 2000
                gds.add_box(L_MET4, 0, bx, y1, bx + 400, y2)
                gds.add_box(L_VIA3, 0, bx, y1 - 500, bx + 400, y1)
                gds.add_box(L_VIA3, 0, bx, y2, bx + 400, y2 + 500)

    # 4. Dense Power Grid for Concurrent 16-MAC Peak Current (Metal 4 & Metal 5 Straps)
    for sx in range(40000, DIE_SIZE - 40000, 45000):
        gds.add_box(L_MET5, 0, sx, 15000, sx + 3000, DIE_SIZE - 15000)
    for sy in range(40000, DIE_SIZE - 40000, 45000):
        gds.add_box(L_MET4, 0, 15000, sy, DIE_SIZE - 15000, sy + 3000)

    # 5. Global Clock Tree Synthesis (H-Tree Clock Distribution)
    mid_x, mid_y = DIE_SIZE // 2, DIE_SIZE // 2
    gds.add_box(L_MET5, 0, mid_x - 1200, 30000, mid_x + 1200, DIE_SIZE - 30000)
    gds.add_box(L_MET4, 0, 30000, mid_y - 1000, DIE_SIZE - 30000, mid_y + 1000)

    # 6. Primary I/O Boundary Pins
    for i in range(4):
        # Activation inputs on Left edge
        gds.add_box(L_PIN, 0, 0, OFFSET_Y + i * PE_PITCH + 20000, 5000, OFFSET_Y + i * PE_PITCH + 50000)
        # Weight inputs on Top edge
        gds.add_box(L_PIN, 0, OFFSET_X + i * PE_PITCH + 20000, DIE_SIZE - 5000, OFFSET_X + i * PE_PITCH + 50000, DIE_SIZE)
        # Partial sum outputs on Bottom edge
        gds.add_box(L_PIN, 0, OFFSET_X + i * PE_PITCH + 20000, 0, OFFSET_X + i * PE_PITCH + 50000, 5000)

    gds.end_structure()
    gds.close()
    print(f"[SUCCESS] Built AI Accelerator GDS: {out_path} ({os.path.getsize(out_path)} bytes)")

if __name__ == "__main__":
    out_file = r"D:\CODE\GGANTIGRAVITY\layout-ai-accelerator\gds\ai_accelerator.gds"
    build_ai_accelerator_layout(out_file)
