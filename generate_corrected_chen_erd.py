#!/usr/bin/env python3
"""
Generates BOTH:
1. Regional_Airport_Network_Chen_ERD_Corrected.drawio  (Valid draw.io XML)
2. Regional_Airport_Network_Chen_ERD_Corrected.svg     (High-res SVG -> PNG)

All single-valued ENUM attributes (role_designation, current_status, travel_class, status)
and passport_number are strictly modeled as single-valued attributes (NOT multivalued).
"""
import html
import os

WORKDIR = "/home/shubham/Documents/sql coursework group"

# Canvas dimensions (wide, spacious, zero overlaps)
W, H = 2200, 1380

# Color themes by domain
THEMES = {
    "infra":  {"fill": "#dbeafe", "stroke": "#2563eb", "text": "#1e3a8a", "attr_fill": "#eff6ff"},
    "fleet":  {"fill": "#dcfce7", "stroke": "#16a34a", "text": "#14532d", "attr_fill": "#f0fdf4"},
    "pass":   {"fill": "#ffedd5", "stroke": "#d97706", "text": "#78350f", "attr_fill": "#fff7ed"},
    "weak":   {"fill": "#fee2e2", "stroke": "#dc2626", "text": "#7f1d1d", "attr_fill": "#fef2f2"},
    "rel":    {"fill": "#fef9c3", "stroke": "#ca8a04", "text": "#713f12"},
}

# Entities: id -> (label, cx, cy, w, h, theme, is_weak)
ENTITIES = {
    "AIRPORT":            ("AIRPORT",            540,  220, 140, 48, "infra", False),
    "TERMINAL":           ("TERMINAL",           960,  220, 145, 48, "infra", False),
    "GATE":               ("GATE",              1380,  220, 135, 48, "infra", False),
    "AIRLINE":            ("AIRLINE",           1880,  220, 140, 48, "fleet", False),

    "STAFF":              ("STAFF",              960,  520, 135, 48, "infra", False),
    "FLIGHT":             ("FLIGHT",            1380,  580, 140, 48, "fleet", False),
    "AIRCRAFT":           ("AIRCRAFT",          1880,  580, 145, 48, "fleet", False),

    "SERVICE":            ("SERVICE",            380,  940, 135, 48, "pass",  False),
    "PASSENGER":          ("PASSENGER",          880,  940, 150, 48, "pass",  False),
    "BOOKING":            ("BOOKING",           1380,  940, 145, 48, "pass",  False),
    "MAINTENANCE_RECORD": ("MAINTENANCE_RECORD",1880,  940, 195, 52, "weak",  True),

    "BAGGAGE":            ("BAGGAGE",           1380, 1240, 145, 52, "weak",  True),
}

# Relationships: id -> (label, cx, cy, w, h, is_identifying, e1, card1, mand1, e2, card2, mand2)
RELATIONSHIPS = {
    "CONTAINS":    ("CONTAINS",    750,  220, 115, 62, False, "AIRPORT",   "1", True,  "TERMINAL",           "N", True),
    "HAS_GATE":    ("HAS",        1170,  220,  95, 56, False, "TERMINAL",  "1", True,  "GATE",               "N", True),
    "ASSIGNED_TO": ("ASSIGNED TO", 960,  370, 125, 64, False, "TERMINAL",  "1", True,  "STAFF",              "N", True),
    "SERVICES":    ("SERVICES",   1380,  400, 110, 60, False, "GATE",      "1", False, "FLIGHT",             "N", True),
    "OWNS":        ("OWNS",       1880,  400, 100, 56, False, "AIRLINE",   "1", True,  "AIRCRAFT",           "N", True),
    "OPERATES":    ("OPERATES",   1640,  400, 112, 60, False, "AIRLINE",   "1", True,  "FLIGHT",             "N", True),
    "USED_FOR":    ("USED FOR",   1640,  580, 112, 60, False, "AIRCRAFT",  "1", False, "FLIGHT",             "N", True),
    "UNDERGOES":   ("UNDERGOES",  1880,  760, 125, 66, True,  "AIRCRAFT",  "1", False, "MAINTENANCE_RECORD", "N", True),
    "HAS_BOOK":    ("HAS",        1380,  760,  95, 56, False, "FLIGHT",    "1", False, "BOOKING",            "N", True),
    "MAKES":       ("MAKES",      1130,  940, 105, 58, False, "PASSENGER", "1", True,  "BOOKING",            "N", True),
    "PURCHASES":   ("PURCHASES",   630,  940, 120, 62, False, "PASSENGER", "M", False, "SERVICE",            "N", False),
    "INCLUDES":    ("INCLUDES",   1380, 1090, 115, 64, True,  "BOOKING",   "1", False, "BAGGAGE",            "N", True),
}

# Attributes: (id, parent_id, label, cx, cy, rx, ry, kind, theme)
# kind: "pk", "partial", "normal", "enum", "derived", "composite"
ATTRIBUTES = [
    # AIRPORT
    ("a_ap_id",    "AIRPORT",  "airport_id",            415, 115, 58, 20, "pk",      "infra"),
    ("a_ap_name",  "AIRPORT",  "name",                  500, 100, 44, 18, "normal",  "infra"),
    ("a_ap_city",  "AIRPORT",  "city",                  585, 100, 42, 18, "normal",  "infra"),
    ("a_ap_iata",  "AIRPORT",  "iata_code",             670, 115, 56, 20, "normal",  "infra"),
    ("a_ap_tot",   "AIRPORT",  "total_terminals",       395, 175, 68, 20, "derived", "infra"),

    # TERMINAL
    ("a_tm_id",    "TERMINAL", "terminal_id",           845, 112, 60, 20, "pk",      "infra"),
    ("a_tm_name",  "TERMINAL", "terminal_name",         960, 100, 68, 20, "normal",  "infra"),
    ("a_tm_cap",   "TERMINAL", "passenger_capacity",   1095, 115, 82, 20, "normal",  "infra"),

    # GATE
    ("a_gt_id",    "GATE",     "gate_id",              1265, 112, 50, 20, "pk",      "infra"),
    ("a_gt_num",   "GATE",     "gate_number",          1380, 100, 62, 20, "normal",  "infra"),
    ("a_gt_stat",  "GATE",     "current_status (ENUM)",1525, 115, 92, 21, "enum",    "infra"),

    # AIRLINE
    ("a_al_id",    "AIRLINE",  "airline_id",           1765, 112, 56, 20, "pk",      "fleet"),
    ("a_al_name",  "AIRLINE",  "name",                 1880, 100, 46, 18, "normal",  "fleet"),
    ("a_al_ctry",  "AIRLINE",  "country_of_registration",2025, 115, 98, 21, "normal","fleet"),

    # STAFF
    ("a_st_id",    "STAFF",    "staff_id",              800, 455, 52, 20, "pk",      "infra"),
    ("a_st_name",  "STAFF",    "name",                  780, 520, 46, 18, "composite","infra"),
    ("a_st_fn",    "a_st_name","first_name",            655, 490, 54, 18, "normal",  "infra"),
    ("a_st_ln",    "a_st_name","last_name",             655, 550, 54, 18, "normal",  "infra"),
    ("a_st_role",  "STAFF",    "role_designation (ENUM)",785, 595, 96, 21, "enum",   "infra"),

    # FLIGHT
    ("a_fl_id",    "FLIGHT",   "flight_id",            1205, 500, 52, 20, "pk",      "fleet"),
    ("a_fl_num",   "FLIGHT",   "flight_number",        1185, 550, 66, 20, "normal",  "fleet"),
    ("a_fl_dep",   "FLIGHT",   "scheduled_departure_time",1165, 602, 100, 20, "normal","fleet"),
    ("a_fl_arr",   "FLIGHT",   "scheduled_arrival_time",  1175, 652, 92, 20, "normal","fleet"),
    ("a_fl_dur",   "FLIGHT",   "flight_duration",      1225, 700, 68, 20, "derived", "fleet"),

    # AIRCRAFT
    ("a_ac_id",    "AIRCRAFT", "aircraft_id",          2065, 515, 58, 20, "pk",      "fleet"),
    ("a_ac_mod",   "AIRCRAFT", "model",                2070, 580, 48, 19, "normal",  "fleet"),
    ("a_ac_cap",   "AIRCRAFT", "seating_capacity",     2075, 645, 76, 20, "normal",  "fleet"),

    # MAINTENANCE_RECORD (Weak Entity)
    ("a_mr_id",    "MAINTENANCE_RECORD", "record_id",          2085, 855, 56, 20, "partial", "weak"),
    ("a_mr_dt",    "MAINTENANCE_RECORD", "date_performed",     2095, 910, 68, 20, "normal",  "weak"),
    ("a_mr_desc",  "MAINTENANCE_RECORD", "description_of_work",2095, 968, 86, 20, "normal",  "weak"),
    ("a_mr_eng",   "MAINTENANCE_RECORD", "inspecting_engineer",2085,1025, 84, 20, "normal",  "weak"),

    # SERVICE
    ("a_sv_id",    "SERVICE",  "service_id",            215, 875, 56, 20, "pk",      "pass"),
    ("a_sv_desc",  "SERVICE",  "description",           210, 940, 60, 20, "normal",  "pass"),
    ("a_sv_fee",   "SERVICE",  "fee",                   215,1005, 42, 18, "normal",  "pass"),

    # PURCHASES relationship attribute
    ("a_pu_dt",    "PURCHASES","purchase_date",         630,1045, 68, 20, "normal",  "pass"),

    # PASSENGER
    ("a_ps_id",    "PASSENGER","passenger_id",          765, 825, 64, 20, "pk",      "pass"),
    ("a_ps_name",  "PASSENGER","name",                  880, 825, 46, 18, "composite","pass"),
    ("a_ps_fn",    "a_ps_name","first_name",            825, 755, 52, 18, "normal",  "pass"),
    ("a_ps_ln",    "a_ps_name","last_name",             935, 755, 52, 18, "normal",  "pass"),
    ("a_ps_pp",    "PASSENGER","passport_number (UQ)", 1015, 825, 86, 20, "normal",  "pass"),
    ("a_ps_tot",   "PASSENGER","total_bookings",        880,1045, 66, 20, "derived", "pass"),

    # BOOKING
    ("a_bk_id",    "BOOKING",  "booking_id",           1560, 860, 58, 20, "pk",      "pass"),
    ("a_bk_seat",  "BOOKING",  "seat_number",          1580, 912, 62, 20, "normal",  "pass"),
    ("a_bk_cls",   "BOOKING",  "travel_class (ENUM)",  1590, 965, 86, 21, "enum",    "pass"),
    ("a_bk_fare",  "BOOKING",  "fare",                 1565,1016, 44, 18, "normal",  "pass"),
    ("a_bk_bcnt",  "BOOKING",  "baggage_count",        1560,1068, 66, 20, "derived", "pass"),

    # BAGGAGE (Weak Entity)
    ("a_bg_id",    "BAGGAGE",  "baggage_id",           1240,1325, 58, 20, "partial", "weak"),
    ("a_bg_wt",    "BAGGAGE",  "weight",               1380,1332, 48, 19, "normal",  "weak"),
    ("a_bg_st",    "BAGGAGE",  "status (ENUM)",        1530,1325, 72, 20, "enum",    "weak"),
]

# Build lookup of center coords for attribute lines
CENTERS = {}
for k, v in ENTITIES.items():
    CENTERS[k] = (v[1], v[2])
for k, v in RELATIONSHIPS.items():
    CENTERS[k] = (v[1], v[2])
for a in ATTRIBUTES:
    CENTERS[a[0]] = (a[3], a[4])

# ============================================================================
# 1. GENERATE HIGH-RESOLUTION SVG
# ============================================================================
svg = []
svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Liberation Sans, Arial, sans-serif">')
svg.append('<rect width="100%" height="100%" fill="#ffffff"/>')

# Title banner
svg.append(f'<rect x="25" y="16" width="{W-50}" height="56" rx="8" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.5"/>')
svg.append(f'<text x="{W/2}" y="42" text-anchor="middle" font-size="21" font-weight="bold" fill="#0f172a">Regional Airport Network Operations System: Complete Chen Notation ER Diagram</text>')
svg.append(f'<text x="{W/2}" y="62" text-anchor="middle" font-size="13" fill="#475569">Strong &amp; Weak Entities, Identifying Relationships, Composite, Derived, Single-Valued ENUM Attributes, Primary &amp; Partial Keys</text>')

# Legend box (left side)
lx, ly, lw, lh = 25, 95, 315, 650
svg.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="8" fill="#f8fafc" stroke="#64748b" stroke-width="1.5"/>')
svg.append(f'<text x="{lx+lw/2}" y="{ly+28}" text-anchor="middle" font-size="14" font-weight="bold" fill="#0f172a">Complete Chen Notation Legend</text>')
svg.append(f'<line x1="{lx+14}" y1="{ly+40}" x2="{lx+lw-14}" y2="{ly+40}" stroke="#cbd5e1" stroke-width="1"/>')

# Legend items
# 1. Strong entity
svg.append(f'<rect x="{lx+20}" y="{ly+58}" width="92" height="30" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>')
svg.append(f'<text x="{lx+66}" y="{ly+77}" text-anchor="middle" font-size="10" font-weight="bold" fill="#1e3a8a">STRONG</text>')
svg.append(f'<text x="{lx+124}" y="{ly+70}" font-size="11" font-weight="bold" fill="#0f172a">Strong Entity</text>')
svg.append(f'<text x="{lx+124}" y="{ly+84}" font-size="10" fill="#475569">Single rectangle; independent PK.</text>')

# 2. Weak entity
svg.append(f'<rect x="{lx+20}" y="{ly+106}" width="92" height="32" fill="#fee2e2" stroke="#dc2626" stroke-width="2"/>')
svg.append(f'<rect x="{lx+24}" y="{ly+110}" width="84" height="24" fill="none" stroke="#dc2626" stroke-width="1.5"/>')
svg.append(f'<text x="{lx+66}" y="{ly+126}" text-anchor="middle" font-size="10" font-weight="bold" fill="#7f1d1d">WEAK</text>')
svg.append(f'<text x="{lx+124}" y="{ly+118}" font-size="11" font-weight="bold" fill="#0f172a">Weak Entity</text>')
svg.append(f'<text x="{lx+124}" y="{ly+132}" font-size="10" fill="#475569">Double rectangle; owner-dependent.</text>')

# 3. Regular relationship
svg.append(f'<polygon points="{lx+66},{ly+152} {lx+110},{ly+174} {lx+66},{ly+196} {lx+22},{ly+174}" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>')
svg.append(f'<text x="{lx+66}" y="{ly+178}" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#713f12">RELATES</text>')
svg.append(f'<text x="{lx+124}" y="{ly+170}" font-size="11" font-weight="bold" fill="#0f172a">Regular Relationship</text>')
svg.append(f'<text x="{lx+124}" y="{ly+184}" font-size="10" fill="#475569">Single diamond between entities.</text>')

# 4. Identifying relationship
svg.append(f'<polygon points="{lx+66},{ly+210} {lx+112},{ly+234} {lx+66},{ly+258} {lx+20},{ly+234}" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>')
svg.append(f'<polygon points="{lx+66},{ly+215} {lx+105},{ly+234} {lx+66},{ly+253} {lx+27},{ly+234}" fill="none" stroke="#ca8a04" stroke-width="1.5"/>')
svg.append(f'<text x="{lx+66}" y="{ly+238}" text-anchor="middle" font-size="9" font-weight="bold" fill="#713f12">IDENTIFIES</text>')
svg.append(f'<text x="{lx+124}" y="{ly+230}" font-size="11" font-weight="bold" fill="#0f172a">Identifying Relationship</text>')
svg.append(f'<text x="{lx+124}" y="{ly+244}" font-size="10" fill="#475569">Double diamond linking weak entity.</text>')

# 5. Primary key
svg.append(f'<ellipse cx="{lx+66}" cy="{ly+286}" rx="46" ry="16" fill="#eff6ff" stroke="#2563eb" stroke-width="1.6"/>')
svg.append(f'<text x="{lx+66}" y="{ly+290}" text-anchor="middle" font-size="10" font-weight="bold" text-decoration="underline" fill="#0f172a">primary_key</text>')
svg.append(f'<text x="{lx+124}" y="{ly+282}" font-size="11" font-weight="bold" fill="#0f172a">Primary Key</text>')
svg.append(f'<text x="{lx+124}" y="{ly+296}" font-size="10" fill="#475569">Solid underline on strong entity.</text>')

# 6. Partial key
svg.append(f'<ellipse cx="{lx+66}" cy="{ly+334}" rx="46" ry="16" fill="#fef2f2" stroke="#dc2626" stroke-width="1.6"/>')
svg.append(f'<text x="{lx+66}" y="{ly+337}" text-anchor="middle" font-size="10" font-weight="bold" fill="#7f1d1d">partial_key</text>')
svg.append(f'<line x1="{lx+36}" y1="{ly+340}" x2="{lx+96}" y2="{ly+340}" stroke="#7f1d1d" stroke-width="1.4" stroke-dasharray="3,2"/>')
svg.append(f'<text x="{lx+124}" y="{ly+330}" font-size="11" font-weight="bold" fill="#0f172a">Partial Key (Discriminator)</text>')
svg.append(f'<text x="{lx+124}" y="{ly+344}" font-size="10" fill="#475569">Dashed underline on weak entity.</text>')

# 7. Enum attribute
svg.append(f'<ellipse cx="{lx+66}" cy="{ly+382}" rx="46" ry="16" fill="#f1f5f9" stroke="#334155" stroke-width="1.6"/>')
svg.append(f'<text x="{lx+66}" y="{ly+386}" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#0f172a">attr (ENUM)</text>')
svg.append(f'<text x="{lx+124}" y="{ly+378}" font-size="11" font-weight="bold" fill="#0f172a">Single-Valued ENUM</text>')
svg.append(f'<text x="{lx+124}" y="{ly+392}" font-size="10" fill="#475569">Fixed domain (NOT multivalued).</text>')

# 8. Derived attribute
svg.append(f'<ellipse cx="{lx+66}" cy="{ly+430}" rx="46" ry="16" fill="#ffffff" stroke="#64748b" stroke-width="1.6" stroke-dasharray="5,3"/>')
svg.append(f'<text x="{lx+66}" y="{ly+434}" text-anchor="middle" font-size="10" fill="#334155">derived_attr</text>')
svg.append(f'<text x="{lx+124}" y="{ly+426}" font-size="11" font-weight="bold" fill="#0f172a">Derived Attribute</text>')
svg.append(f'<text x="{lx+124}" y="{ly+440}" font-size="10" fill="#475569">Computed; omitted from tables.</text>')

# 9. Composite attribute
svg.append(f'<ellipse cx="{lx+44}" cy="{ly+484}" rx="28" ry="13" fill="#ffffff" stroke="#334155" stroke-width="1.4"/>')
svg.append(f'<text x="{lx+44}" y="{ly+488}" text-anchor="middle" font-size="9" fill="#0f172a">name</text>')
svg.append(f'<line x1="{lx+70}" y1="{ly+478}" x2="{lx+86}" y2="{ly+470}" stroke="#475569" stroke-width="1.2"/>')
svg.append(f'<line x1="{lx+70}" y1="{ly+490}" x2="{lx+86}" y2="{ly+498}" stroke="#475569" stroke-width="1.2"/>')
svg.append(f'<ellipse cx="{lx+100}" cy="{ly+468}" rx="18" ry="10" fill="#ffffff" stroke="#334155" stroke-width="1.2"/>')
svg.append(f'<text x="{lx+100}" y="{ly+471}" text-anchor="middle" font-size="8" fill="#0f172a">first</text>')
svg.append(f'<ellipse cx="{lx+100}" cy="{ly+500}" rx="18" ry="10" fill="#ffffff" stroke="#334155" stroke-width="1.2"/>')
svg.append(f'<text x="{lx+100}" y="{ly+503}" text-anchor="middle" font-size="8" fill="#0f172a">last</text>')
svg.append(f'<text x="{lx+124}" y="{ly+480}" font-size="11" font-weight="bold" fill="#0f172a">Composite Attribute</text>')
svg.append(f'<text x="{lx+124}" y="{ly+494}" font-size="10" fill="#475569">Split into atomic columns (1NF).</text>')

# Participation & Domains summary box inside legend
svg.append(f'<line x1="{lx+14}" y1="{ly+522}" x2="{lx+lw-14}" y2="{ly+522}" stroke="#cbd5e1" stroke-width="1"/>')
svg.append(f'<text x="{lx+18}" y="{ly+542}" font-size="11" font-weight="bold" fill="#0f172a">Participation &amp; Cardinality:</text>')
svg.append(f'<line x1="{lx+18}" y1="{ly+558}" x2="{lx+60}" y2="{ly+558}" stroke="#0f172a" stroke-width="3.8"/>')
svg.append(f'<text x="{lx+68}" y="{ly+562}" font-size="10.5" fill="#1e293b">Mandatory / Total Participation</text>')
svg.append(f'<line x1="{lx+18}" y1="{ly+580}" x2="{lx+60}" y2="{ly+580}" stroke="#0f172a" stroke-width="1.4"/>')
svg.append(f'<text x="{lx+68}" y="{ly+584}" font-size="10.5" fill="#1e293b">Optional / Partial Participation</text>')
svg.append(f'<text x="{lx+18}" y="{ly+608}" font-size="10" fill="#334155"><tspan font-weight="bold">ENUM Domains:</tspan></text>')
svg.append(f'<text x="{lx+18}" y="{ly+623}" font-size="9.2" fill="#475569">• role_designation: ground crew, check-in, ATC</text>')
svg.append(f'<text x="{lx+18}" y="{ly+637}" font-size="9.2" fill="#475569">• current_status: boarding, closed, available</text>')

# 1a. Draw attribute connector lines first (under shapes)
for (aid, parent, label, cx, cy, rx, ry, kind, theme) in ATTRIBUTES:
    px, py = CENTERS[parent]
    dash = ' stroke-dasharray="4,3"' if kind == "derived" else ""
    svg.append(f'<line x1="{px}" y1="{py}" x2="{cx}" y2="{cy}" stroke="#64748b" stroke-width="1.3"{dash}/>')

# 1b. Draw relationship connector lines (thick=mandatory, thin=optional) + cardinality pills
def draw_rel_line(x1, y1, x2, y2, card, mandatory):
    sw = "3.6" if mandatory else "1.4"
    svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#0f172a" stroke-width="{sw}"/>')
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    svg.append(f'<rect x="{mx-11}" y="{my-10}" width="22" height="20" rx="4" fill="#ffffff" stroke="none"/>')
    svg.append(f'<text x="{mx}" y="{my+5}" text-anchor="middle" font-size="12" font-weight="bold" fill="#0f172a">{card}</text>')

for rid, (label, rcx, rcy, rw, rh, is_id, e1, c1, m1, e2, c2, m2) in RELATIONSHIPS.items():
    x1, y1 = CENTERS[e1]
    x2, y2 = CENTERS[e2]
    draw_rel_line(x1, y1, rcx, rcy, c1, m1)
    draw_rel_line(rcx, rcy, x2, y2, c2, m2)

# 1c. Draw Entities
for eid, (label, cx, cy, w, h, theme, is_weak) in ENTITIES.items():
    t = THEMES[theme]
    x, y = cx - w/2, cy - h/2
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="2.2"/>')
    if is_weak:
        svg.append(f'<rect x="{x+5}" y="{y+5}" width="{w-10}" height="{h-10}" fill="none" stroke="{t["stroke"]}" stroke-width="1.5"/>')
    svg.append(f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-size="13.5" font-weight="bold" fill="{t["text"]}">{html.escape(label)}</text>')

# 1d. Draw Relationships (Diamonds)
for rid, (label, cx, cy, w, h, is_id, *_rest) in RELATIONSHIPS.items():
    t = THEMES["rel"]
    pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
    svg.append(f'<polygon points="{pts}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="2.2"/>')
    if is_id:
        iw, ih = w - 12, h - 10
        ipts = f"{cx},{cy-ih/2} {cx+iw/2},{cy} {cx},{cy+ih/2} {cx-iw/2},{cy}"
        svg.append(f'<polygon points="{ipts}" fill="none" stroke="{t["stroke"]}" stroke-width="1.5"/>')
    svg.append(f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="11.5" font-weight="bold" fill="{t["text"]}">{html.escape(label)}</text>')

# 1e. Draw Attributes (Ovals)
for (aid, parent, label, cx, cy, rx, ry, kind, theme) in ATTRIBUTES:
    t = THEMES[theme]
    dash = ' stroke-dasharray="5,3"' if kind == "derived" else ""
    fill = t["attr_fill"] if kind in ("pk", "partial", "enum") else "#ffffff"
    sw = "1.8" if kind in ("pk", "partial", "enum") else "1.4"
    svg.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{t["stroke"]}" stroke-width="{sw}"{dash}/>')
    weight = ' font-weight="bold"' if kind in ("pk", "partial", "enum") else ""
    deco = ' text-decoration="underline"' if kind == "pk" else ""
    svg.append(f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="11.2"{weight}{deco} fill="#0f172a">{html.escape(label)}</text>')
    if kind == "partial":
        uw = min(rx - 14, len(label) * 3.4)
        svg.append(f'<line x1="{cx-uw}" y1="{cy+8}" x2="{cx+uw}" y2="{cy+8}" stroke="#7f1d1d" stroke-width="1.5" stroke-dasharray="3,2"/>')

svg.append("</svg>")

svg_path = os.path.join(WORKDIR, "Regional_Airport_Network_Chen_ERD_Corrected.svg")
with open(svg_path, "w", encoding="utf-8") as f:
    f.write("\n".join(svg))
print(f"Wrote {svg_path}")

# ============================================================================
# 2. GENERATE VALID DRAW.IO XML (.drawio) WITH IDENTICAL STRUCTURE
# ============================================================================
cells = []
cells.append('        <mxCell id="0" />')
cells.append('        <mxCell id="1" parent="0" />')

# Title
cells.append(f'''        <mxCell id="title" value="&lt;b&gt;Regional Airport Network Operations System: Complete Chen Notation ER Diagram&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size:11px;&quot; color=&quot;#475569&quot;&gt;Strong &amp;amp; Weak Entities, Identifying Relationships, Composite, Derived &amp;amp; Single-Valued ENUM Attributes&lt;/font&gt;" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#f8fafc;strokeColor=#94a3b8;fontSize=16;align=center;verticalAlign=middle;" vertex="1" parent="1">
          <mxGeometry x="25" y="16" width="{W-50}" height="56" as="geometry" />
        </mxCell>''')

# Legend summary box in draw.io
legend_html = html.escape(
    "<b>Complete Chen Notation Legend</b><br><br>"
    "• <b>Single Rectangle:</b> Strong Entity<br>"
    "• <b>Double Rectangle:</b> Weak Entity (MAINTENANCE_RECORD, BAGGAGE)<br>"
    "• <b>Single Diamond:</b> Regular Relationship<br>"
    "• <b>Double Diamond:</b> Identifying Relationship<br>"
    "• <b>Solid Underline Oval:</b> Primary Key<br>"
    "• <b>Dashed Underline Oval:</b> Partial Key<br>"
    "• <b>Single Oval (ENUM):</b> Single-Valued ENUM (NOT multivalued)<br>"
    "• <b>Dashed Oval:</b> Derived Attribute<br>"
    "• <b>Thick Line (3.5px):</b> Mandatory / Total Participation<br>"
    "• <b>Thin Line (1.5px):</b> Optional / Partial Participation<br><br>"
    "<b>ENUM Domains:</b><br>"
    "role_designation: ground crew, check-in agent, ATC<br>"
    "current_status: boarding, closed, available<br>"
    "travel_class: economy, business, first<br>"
    "baggage.status: checked-in, in-transit, delivered, lost"
)
cells.append(f'''        <mxCell id="legend" value="{legend_html}" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#f8fafc;strokeColor=#64748b;fontSize=11;align=left;verticalAlign=top;spacing=10;" vertex="1" parent="1">
          <mxGeometry x="25" y="95" width="315" height="390" as="geometry" />
        </mxCell>''')

# Entities in draw.io
for eid, (label, cx, cy, w, h, theme, is_weak) in ENTITIES.items():
    t = THEMES[theme]
    shape = "shape=ext;double=1;" if is_weak else ""
    style = f"{shape}whiteSpace=wrap;html=1;fillColor={t['fill']};strokeColor={t['stroke']};fontColor={t['text']};fontStyle=1;fontSize=13;strokeWidth=2;"
    cells.append(f'''        <mxCell id="e_{eid}" value="{html.escape(label)}" style="{style}" vertex="1" parent="1">
          <mxGeometry x="{int(cx-w/2)}" y="{int(cy-h/2)}" width="{w}" height="{h}" as="geometry" />
        </mxCell>''')

# Relationships in draw.io
for rid, (label, cx, cy, w, h, is_id, e1, c1, m1, e2, c2, m2) in RELATIONSHIPS.items():
    t = THEMES["rel"]
    shape = "shape=rhombus;double=1;" if is_id else "rhombus;"
    style = f"{shape}whiteSpace=wrap;html=1;fillColor={t['fill']};strokeColor={t['stroke']};fontColor={t['text']};fontStyle=1;fontSize=11;strokeWidth=2;"
    cells.append(f'''        <mxCell id="r_{rid}" value="{html.escape(label)}" style="{style}" vertex="1" parent="1">
          <mxGeometry x="{int(cx-w/2)}" y="{int(cy-h/2)}" width="{w}" height="{h}" as="geometry" />
        </mxCell>''')

    # Edges e1 -> rid and rid -> e2
    sw1 = 3.5 if m1 else 1.5
    sw2 = 3.5 if m2 else 1.5
    cells.append(f'''        <mxCell id="re_{rid}_1" value="{c1}" style="endArrow=none;html=1;strokeColor=#0f172a;strokeWidth={sw1};fontStyle=1;fontSize=12;labelBackgroundColor=#ffffff;" edge="1" parent="1" source="e_{e1}" target="r_{rid}">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>''')
    cells.append(f'''        <mxCell id="re_{rid}_2" value="{c2}" style="endArrow=none;html=1;strokeColor=#0f172a;strokeWidth={sw2};fontStyle=1;fontSize=12;labelBackgroundColor=#ffffff;" edge="1" parent="1" source="r_{rid}" target="e_{e2}">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>''')

# Attributes in draw.io
for (aid, parent, label, cx, cy, rx, ry, kind, theme) in ATTRIBUTES:
    t = THEMES[theme]
    fill = t["attr_fill"] if kind in ("pk", "partial", "enum") else "#ffffff"
    dashed = "dashed=1;" if kind == "derived" else ""
    val = f"&lt;b&gt;&lt;u&gt;{html.escape(label)}&lt;/u&gt;&lt;/b&gt;" if kind == "pk" else (
          f"&lt;b&gt;{html.escape(label)}&lt;/b&gt;" if kind in ("partial", "enum") else html.escape(label))
    style = f"ellipse;whiteSpace=wrap;html=1;{dashed}fillColor={fill};strokeColor={t['stroke']};fontColor=#0f172a;fontSize=11;strokeWidth=1.5;"
    cells.append(f'''        <mxCell id="at_{aid}" value="{val}" style="{style}" vertex="1" parent="1">
          <mxGeometry x="{int(cx-rx)}" y="{int(cy-ry)}" width="{int(rx*2)}" height="{int(ry*2)}" as="geometry" />
        </mxCell>''')

    # Parent target id
    if parent in ENTITIES:
        pid = f"e_{parent}"
    elif parent in RELATIONSHIPS:
        pid = f"r_{parent}"
    else:
        pid = f"at_{parent}"
    edash = "dashed=1;" if kind == "derived" else ""
    cells.append(f'''        <mxCell id="ae_{aid}" value="" style="endArrow=none;html=1;{edash}strokeColor=#64748b;strokeWidth=1.2;" edge="1" parent="1" source="at_{aid}" target="{pid}">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>''')

drawio_xml = f'''<mxfile host="app.diagrams.net" modified="2026-12-16T09:15:00.000Z" agent="Antigravity" version="24.7.17" type="device">
  <diagram id="airport-chen-erd-corrected" name="Regional Airport Network Chen ERD">
    <mxGraphModel dx="1800" dy="1100" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0">
      <root>
{chr(10).join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''

drawio_path = os.path.join(WORKDIR, "Regional_Airport_Network_Chen_ERD_Corrected.drawio")
with open(drawio_path, "w", encoding="utf-8") as f:
    f.write(drawio_xml)
print(f"Wrote {drawio_path}")
