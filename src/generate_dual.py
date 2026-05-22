"""
Strauss Jura — Dual enclosure generator (FreeCAD headless)
============================================================
INDOOR  : ESP32 master + IR LED emitter + 2 buttons + LCD + DHT22 (interior)
OUTDOOR : ESP32 slave  + DHT22 IP65 (exterior), ESP-NOW link to indoor

Run with:
    freecadcmd src/generate_dual.py

Outputs (relative to CWD):
    /tmp/v4_indoor.FCStd   /tmp/v4_indoor.stl
    /tmp/v4_outdoor.FCStd  /tmp/v4_outdoor.stl

License: MIT (see LICENSE). FreeCAD itself is LGPL-2.1+.
"""
import os, sys
# Adjust this to your local FreeCAD install if not on PATH:
_FC_LIB = os.environ.get("FREECAD_LIB", "/usr/lib/freecad-python3/lib")
if os.path.isdir(_FC_LIB):
    sys.path.append(_FC_LIB)
import FreeCAD as App
import Part
from FreeCAD import Vector

# ============================================
# CAISSON 1 - INDOOR (salon, plus gros)
# ============================================
DOC_IN = App.newDocument("Strauss_INDOOR")
W, D, H = 105.0, 32.0, 80.0
WALL = 2.5

outer = Part.makeBox(W, D, H)
inner = Part.makeBox(W-2*WALL, D-2*WALL, H-WALL).translate(Vector(WALL, WALL, 0))
base_in = outer.cut(inner)

# Joint EPDM IP54 (indoor moins strict, mais bien)
LIP_W = 4.0; LIP_H = 1.5; JOINT_W = 2.0
groove_outer = Part.makeBox(W-LIP_W*0.5, D-LIP_W*0.5, LIP_H).translate(Vector(LIP_W*0.25, LIP_W*0.25, H-LIP_H))
base_in = base_in.cut(groove_outer)
lip = Part.makeBox(W-2*(LIP_W+JOINT_W), D-2*(LIP_W+JOINT_W), LIP_H).translate(
    Vector(LIP_W+JOINT_W, LIP_W+JOINT_W, H-LIP_H))
base_in = base_in.fuse(lip)

# LCD opening
LCD_W = 72.0; LCD_H = 26.0
lcd_x = (W-LCD_W)/2; lcd_z = 10.0
base_in = base_in.cut(Part.makeBox(LCD_W, WALL*2, LCD_H).translate(Vector(lcd_x, -WALL/2, lcd_z)))

# 2 buttons + LED
for x_btn in [20, W-20]:
    btn = Part.makeCylinder(12/2, WALL*3)
    btn.rotate(Vector(0,0,0), Vector(1,0,0), -90)
    btn.translate(Vector(x_btn, -WALL, lcd_z + LCD_H + 18))
    base_in = base_in.cut(btn)
led = Part.makeCylinder(5/2, WALL*3)
led.rotate(Vector(0,0,0), Vector(1,0,0), -90)
led.translate(Vector(W/2, -WALL, lcd_z + LCD_H + 18))
base_in = base_in.cut(led)

# IR LED face avant (orientée vers poêle, ⌀5mm)
ir_emit = Part.makeCylinder(5.5/2, WALL*3)
ir_emit.rotate(Vector(0,0,0), Vector(1,0,0), -90)
ir_emit.translate(Vector(W/2, -WALL, H - 12))
base_in = base_in.cut(ir_emit)

# USB micro arrière
base_in = base_in.cut(Part.makeBox(14, WALL*2, 8).translate(Vector((W-14)/2, D-WALL*1.5, 6)))

# Slot DHT22 interne (grille ventilation 8 trous pour aération sonde)
for ix in range(4):
    for iy in range(2):
        slot = Part.makeBox(3, WALL*2, 6).translate(Vector(10 + ix*8, D-WALL*1.5, 30 + iy*10))
        base_in = base_in.cut(slot)

# Oreilles serflex (pas obligatoire indoor mais utile)
for x_pos in [-8, W]:
    ear = Part.makeBox(8, 3, 12).translate(Vector(x_pos, D/2 - 1.5, (H-12)/2))
    base_in = base_in.fuse(ear)
    hole = Part.makeCylinder(2, 6)
    hole.rotate(Vector(0,0,0), Vector(1,0,0), 90)
    hole.translate(Vector(x_pos + 4, D/2, H/2))
    base_in = base_in.cut(hole)

# Piliers M3 inserts
for cx, cy in [(7, 7), (W-7, 7), (7, D-7), (W-7, D-7)]:
    pillar = Part.makeCylinder(5.5/2 + 1, H*0.85)
    pillar.translate(Vector(cx, cy, 0))
    base_in = base_in.fuse(pillar)
    base_in = base_in.cut(Part.makeCylinder(5.5/2, 6).translate(Vector(cx, cy, H*0.85 - 6)))

obj_in = DOC_IN.addObject("Part::Feature", "BoitierIndoor")
obj_in.Shape = base_in
DOC_IN.recompute()
DOC_IN.saveAs("/tmp/v4_indoor.FCStd")
import Mesh
Mesh.export([obj_in], "/tmp/v4_indoor.stl")
print(f"INDOOR base volume: {base_in.Volume/1000:.2f} cm³ | {W}x{D}x{H}mm")

# ============================================
# CAISSON 2 - OUTDOOR (IP65 strict, plus petit)
# ============================================
DOC_OUT = App.newDocument("Strauss_OUTDOOR")
Wo, Do, Ho = 70.0, 40.0, 50.0  # plus compact
WALLo = 3.0  # plus épais pour IP65 robuste

outer_o = Part.makeBox(Wo, Do, Ho)
inner_o = Part.makeBox(Wo-2*WALLo, Do-2*WALLo, Ho-WALLo).translate(Vector(WALLo, WALLo, 0))
base_out = outer_o.cut(inner_o)

# Joint IP65 RENFORCÉ (gorge 5×2mm)
LIP_Wo = 5.0; LIP_Ho = 2.0; JOINT_Wo = 2.5
go = Part.makeBox(Wo-LIP_Wo*0.5, Do-LIP_Wo*0.5, LIP_Ho).translate(Vector(LIP_Wo*0.25, LIP_Wo*0.25, Ho-LIP_Ho))
base_out = base_out.cut(go)
lip_o = Part.makeBox(Wo-2*(LIP_Wo+JOINT_Wo), Do-2*(LIP_Wo+JOINT_Wo), LIP_Ho).translate(
    Vector(LIP_Wo+JOINT_Wo, LIP_Wo+JOINT_Wo, Ho-LIP_Ho))
base_out = base_out.fuse(lip_o)

# Cap M3 inserts × 6 (renforcé pour IP65)
INSERT_D = 5.5
PILLAR_Ho = Ho * 0.80
for cx, cy in [(6, 6), (Wo-6, 6), (6, Do-6), (Wo-6, Do-6), (Wo/2, 6), (Wo/2, Do-6)]:
    pillar = Part.makeCylinder(INSERT_D/2 + 1, PILLAR_Ho)
    pillar.translate(Vector(cx, cy, 0))
    base_out = base_out.fuse(pillar)
    base_out = base_out.cut(Part.makeCylinder(INSERT_D/2, 6).translate(Vector(cx, cy, PILLAR_Ho - 6)))

# DHT22 grille protégée (PROTECTION pluie - chicane labyrinthe)
# Grille basse pour airflow capteur mais étanche eau (3 fentes inclinées vers le bas)
for iy in range(3):
    slot = Part.makeBox(20, WALLo*1.5, 2).translate(Vector(Wo/2 - 10, Do-WALLo*1.5, 8 + iy*4))
    base_out = base_out.cut(slot)
# Casquette pluie (overhang dessus de la grille pour protéger)
casquette = Part.makeBox(26, 6, 2).translate(Vector(Wo/2 - 13, Do, 20))
base_out = base_out.fuse(casquette)

# USB micro pour programmation (sera bouché par presse-étoupe ou silicone en service)
pe_usb = Part.makeCylinder(8.5/2, WALLo*3)
pe_usb.rotate(Vector(0,0,0), Vector(0,1,0), 90)
pe_usb.translate(Vector(-WALLo, Do/2, Ho/2))
base_out = base_out.cut(pe_usb)

# Fixation mur via 2 oreilles top
for x_ear in [-8, Wo]:
    ear = Part.makeBox(8, 4, 15).translate(Vector(x_ear, 5, Ho - 15))
    base_out = base_out.fuse(ear)
    base_out = base_out.cut(Part.makeCylinder(2.2, 5).translate(Vector(x_ear + 4, 5, Ho - 7)))

obj_out = DOC_OUT.addObject("Part::Feature", "BoitierOutdoor")
obj_out.Shape = base_out
DOC_OUT.recompute()
DOC_OUT.saveAs("/tmp/v4_outdoor.FCStd")
Mesh.export([obj_out], "/tmp/v4_outdoor.stl")
print(f"OUTDOOR base volume: {base_out.Volume/1000:.2f} cm³ | {Wo}x{Do}x{Ho}mm")
