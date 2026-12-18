#!/usr/bin/env python3
"""
Generates a clean classic textbook-style MapReduce diagram (matching the user's
reference style: sky-blue boxes, 6 stages: Input -> Splitting -> Mapping ->
Shuffling -> Reducing -> Final result) for Part C Smart Electricity Grid.
"""
import html
import os
import subprocess

WORKDIR = "/home/shubham/Documents/sql coursework group"

W, H = 1540, 740

BOX_FILL = "#99ccff"
BOX_STROKE = "#2c4c70"
TEXT_COLOR = "#111111"

svg = []
svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Liberation Sans, Arial, Helvetica, sans-serif">')
svg.append("""  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1.2 L 9.5 5 L 0 8.8 z" fill="#1e293b"/>
    </marker>
  </defs>""")
svg.append(f'  <rect width="{W}" height="{H}" fill="#ffffff"/>')

# Title
svg.append(f'  <text x="{W/2}" y="42" text-anchor="middle" font-size="21" font-weight="normal" fill="{TEXT_COLOR}">The overall MapReduce substation consumption process</text>')

# Column centers & headers
COLS = [
    ("Input",        145),
    ("Splitting",    420),
    ("Mapping",      695),
    ("Shuffling",    970),
    ("Reducing",    1210),
    ("Final result",1425),
]
for label, cx in COLS:
    svg.append(f'  <text x="{cx}" y="86" text-anchor="middle" font-size="18" fill="{TEXT_COLOR}">{label}</text>')

def draw_box(x, y, w, h, lines, font_size=12.5, line_h=20):
    svg.append(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{BOX_FILL}" stroke="{BOX_STROKE}" stroke-width="1.2"/>')
    total_h = len(lines) * line_h
    start_y = y + (h - total_h) / 2 + line_h * 0.76
    ys = []
    for i, line in enumerate(lines):
        ly = start_y + i * line_h
        ys.append(ly - 4)
        svg.append(f'  <text x="{x + w/2}" y="{ly:.1f}" text-anchor="middle" font-size="{font_size}" fill="{TEXT_COLOR}">{html.escape(line)}</text>')
    return ys

def arrow(x1, y1, x2, y2):
    svg.append(f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#1e293b" stroke-width="1.15" marker-end="url(#arr)"/>')

# 1. Input box (all 7 records matching Part C Task 1 SQL)
in_lines = [
    "40201, 5, 3240.5, ..., 1, 2025",
    "40202, 9, 2985.2, ..., 1, 2025",
    "40217, 5, 3110.0, ..., 1, 2025",
    "40233, 9, 4025.8, ..., 4, 2025",
    "40233, 14, 2870.4, ..., 4, 2025",
    "40259, 3, 3560.9, ..., 7, 2025",
    "40271, 14, 3890.1, ..., 10, 2025",
]
in_x, in_y, in_w, in_h = 25, 315, 240, 175
draw_box(in_x, in_y, in_w, in_h, in_lines, font_size=12, line_h=21)

# 2. Splitting (3 splits)
splits = [
    (160, ["40201, 5, 3240.5, ..., 1, 2025", "40202, 9, 2985.2, ..., 1, 2025"]),
    (360, ["40217, 5, 3110.0, ..., 1, 2025", "40233, 9, 4025.8, ..., 4, 2025"]),
    (550, ["40233, 14, 2870.4, ..., 4, 2025", "40259, 3, 3560.9, ..., 7, 2025", "40271, 14, 3890.1, ..., 10, 2025"]),
]
sp_x, sp_w = 305, 230
sp_centers = []
for sy, slines in splits:
    sh = max(62, len(slines) * 23 + 20)
    draw_box(sp_x, sy, sp_w, sh, slines, font_size=11.8, line_h=21)
    sp_centers.append((sy, sh))

# Arrows Input -> Splitting
arrow(in_x + in_w, in_y + 35, sp_x - 2, splits[0][0] + 35)
arrow(in_x + in_w, in_y + in_h/2, sp_x - 2, splits[1][0] + 33)
arrow(in_x + in_w, in_y + in_h - 35, sp_x - 2, splits[2][0] + 40)

# 3. Mapping (3 mapper boxes emitting (SubstationNo, YearId, MonthId), Units)
maps = [
    (155, [
        ("(5, 2025, 1), 3240.5", "5_2025_1"),
        ("(9, 2025, 1), 2985.2", "9_2025_1"),
    ]),
    (355, [
        ("(5, 2025, 1), 3110.0", "5_2025_1"),
        ("(9, 2025, 4), 4025.8", "9_2025_4"),
    ]),
    (545, [
        ("(14, 2025, 4), 2870.4",  "14_2025_4"),
        ("(3, 2025, 7), 3560.9",   "3_2025_7"),
        ("(14, 2025, 10), 3890.1", "14_2025_10"),
    ]),
]
mp_x, mp_w = 595, 200
map_emit_points = []  # (key_id, y)
for idx, (my, entries) in enumerate(maps):
    mlines = [e[0] for e in entries]
    mh = max(72, len(mlines) * 24 + 22)
    ys = draw_box(mp_x, my, mp_w, mh, mlines, font_size=12.5, line_h=23)
    for (txt, kid), ly in zip(entries, ys):
        map_emit_points.append((kid, ly))
    # Arrow Splitting -> Mapping
    sy, sh = sp_centers[idx]
    arrow(sp_x + sp_w, sy + sh/2, mp_x - 2, my + mh/2)

# 4. Shuffling (6 grouped boxes, sorted by SubstationNo, YearId, MonthId)
shuf_specs = [
    ("3_2025_7",   122, ["(3, 2025, 7), 3560.9"]),
    ("5_2025_1",   208, ["(5, 2025, 1), 3240.5", "(5, 2025, 1), 3110.0"]),
    ("9_2025_1",   318, ["(9, 2025, 1), 2985.2"]),
    ("9_2025_4",   404, ["(9, 2025, 4), 4025.8"]),
    ("14_2025_4",  490, ["(14, 2025, 4), 2870.4"]),
    ("14_2025_10", 576, ["(14, 2025, 10), 3890.1"]),
]
sh_x, sh_w = 870, 200
shuf_targets = {}  # key_id -> list of y points (1 per incoming item)
shuf_mids = {}     # key_id -> mid y
for kid, shy, slines in shuf_specs:
    shh = max(56, len(slines) * 24 + 24)
    ys = draw_box(sh_x, shy, sh_w, shh, slines, font_size=12.5, line_h=23)
    shuf_targets[kid] = list(ys)
    shuf_mids[kid] = shy + shh / 2

# Arrows Mapping -> Shuffling (exact item-to-group arrows!)
for kid, src_y in map_emit_points:
    dst_y = shuf_targets[kid].pop(0)
    arrow(mp_x + mp_w, src_y, sh_x - 2, dst_y)

# 5. Reducing (6 reduced boxes)
red_specs = [
    ("3_2025_7",   "(3, 2025, 7), 3560.9"),
    ("5_2025_1",   "(5, 2025, 1), 6350.5"),
    ("9_2025_1",   "(9, 2025, 1), 2985.2"),
    ("9_2025_4",   "(9, 2025, 4), 4025.8"),
    ("14_2025_4",  "(14, 2025, 4), 2870.4"),
    ("14_2025_10", "(14, 2025, 10), 3890.1"),
]
rd_x, rd_w, rd_h = 1120, 180, 50
rd_mids = []
for kid, rline in red_specs:
    ry = shuf_mids[kid] - rd_h / 2
    draw_box(rd_x, ry, rd_w, rd_h, [rline], font_size=12.2, line_h=20)
    arrow(sh_x + sh_w, shuf_mids[kid], rd_x - 2, shuf_mids[kid])
    rd_mids.append(shuf_mids[kid])

# 6. Final result (single combined output box)
fin_lines = [r[1] for r in red_specs]
fn_x, fn_y, fn_w, fn_h = 1340, 290, 180, 185
fin_ys = draw_box(fn_x, fn_y, fn_w, fn_h, fin_lines, font_size=12.2, line_h=25)

# Arrows Reducing -> Final result
for i, rmy in enumerate(rd_mids):
    arrow(rd_x + rd_w, rmy, fn_x - 2, fin_ys[i])

# Subtle footnote clarifying composite key
svg.append(f'  <text x="{W/2}" y="{H - 22}" text-anchor="middle" font-size="12.5" fill="#475569">Key format: (SubstationNo, YearId, MonthId)  |  Value: UnitsConsumed (non-essential columns ReadingNo, Households, Revenue, QtrId dropped in Mapping)</text>')

svg.append('</svg>')

svg_path = os.path.join(WORKDIR, "mapreduce_diagram.svg")
png_path = os.path.join(WORKDIR, "mapreduce_diagram.png")
with open(svg_path, "w", encoding="utf-8") as f:
    f.write("\n".join(svg))
subprocess.run(["rsvg-convert", "-w", "2800", svg_path, "-o", png_path], check=True)
print(f"Generated {png_path}")
